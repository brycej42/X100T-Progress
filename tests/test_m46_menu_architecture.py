# SPDX-License-Identifier: GPL-2.0-or-later
"""M46 host tier: the native menu architecture (X100T_M46_MENU_ARCHITECTURE.md). Stock-site checks against the verified
firmware image, the tab-6 icon derivation, value alignment arithmetic, and recorded-output checks of the final runs
(reports/m46-prov/results.json). No emulator run, no camera."""
import json
import struct
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu, menu_abi, still_effects as S, stock_image  # noqa: E402

RESULTS = json.loads((DEV / 'reports/m46-prov/results.json').read_text())


@pytest.fixture(scope='module')
def image():
    return menu_abi.Image(stock_image.load(menu_abi.FIRMWARE).regions)


# ---------------- stock sites the installer checks before writing ----------------
def test_tab_count_immediates_are_stock_fives(image):
    for site, (stock, sixth) in S.TAB_COUNT_SITES.items():
        assert image.word(site) == stock and stock & 0xff == 5 and sixth == stock + 1


def test_tab_icon_draws_are_stock_calls(image):
    for site in S.TAB_DRAW_SITES:
        assert image.word(site) == struct.unpack('<I', S.bl(site, S.TAB_ICON_DRAW))[0]
    assert image.word(S.TITLE_GRID_SITE) == struct.unpack('<I', S.bl(S.TITLE_GRID_SITE, S.TAB_ICON_DRAW))[0]
    assert image.word(S.PAGE_VALUE_SITE) == struct.unpack('<I', S.bl(S.PAGE_VALUE_SITE, S.MENU_RECORD_LOOKUP))[0]


def test_ok_handler_choices_are_stock(image):
    assert image.word(S.OK_POPUP_SITE) == S.OK_POPUP_WORD == 0xe3a00011
    assert image.word(S.OK_OPEN) == 0xe3a00010


def test_page_screen_group_constant_is_stock(image):
    assert image.word(S.SCREEN_GROUP_SITE) == S.SCREEN_GROUP_WORD == 0xe3a0002e


@pytest.mark.parametrize('group', fx_menu.PAGE_GROUPS)
def test_page_groups_are_empty_shooting_side_slots(image, group):
    assert 1 <= group <= 0x2f and image.word(fx_menu.GROUP_ROOTS + 4 * group) == 0
    assert 0x19ee000 <= image.word(S.TITLE_CASES + 4 * (group - S.TITLE_FIRST_GROUP)) < S.TITLE_DONE
    assert 0x106f000 <= image.word(S.SCREEN_CASES + 4 * group) < 0x1072000


def test_movie_setup_is_the_page_template(image):
    assert image.word(fx_menu.GROUP_ROOTS + 4 * fx_menu.MOVIE_GROUP) == fx_menu.MOVIE_SETUP
    assert image.word(fx_menu.MOVIE_SETUP) == fx_menu.MOVIE_GROUP and image.word(fx_menu.MOVIE_SETUP + 8) == 0x17d


def test_page_settings_are_outside_the_effect_values():
    # M55 correction: four pages, and effect values are now 0x3e0-0x3e7 and 0x3f8-0x3fa (LIGHT LEAKS); no page setting is one.
    # M56 correction: six pages (CREATIVE EFFECTS, FILM BORDERS); effect values reach 0x3fc (FILM BORDERS).
    # M57 correction: seven pages (+ DATE STAMP); DATE STAMP's values are 0x3ec-0x3ef.
    # M64 correction: eight pages (+ MONOCHROMATIC COLOR, setting 0x3f7); effect values reach 0x3ff (NEGATIVE 0x3fd,
    # MONOCHROMATIC COLOR 0x3fe-0x3ff), so every page setting is checked against every effect value.
    # M66 correction: nine pages (+ SETTING CONTROL, setting 0x401); its policies are 0x402-0x409.
    effects = (set(range(fx_menu.FIRST_SETTING, fx_menu.FIRST_SETTING + 8)) | set(range(0x3f8, 0x400)) | set(range(0x3ec, 0x3f0)) |
               set(range(0x402, 0x40a)))
    # M76 correction (2026-12-11): RENAME RECIPE (X100T_M76_RECIPE_NAMING.md): + its page setting 0x410.
    assert not effects & set(fx_menu.PAGE_SETTINGS) and len(set(fx_menu.PAGE_SETTINGS)) == 10


# ---------------- tab 6 icons: stock artwork only ----------------
@pytest.mark.parametrize('key', [key for pair in fx_menu.TAB_FIVE for key in pair])
def test_sixth_tab_icon_is_the_fifth_with_stock_digit_six(key):
    import gvff
    derived = gvff.GVFF.parse(fx_menu.tab_six_icon(None, key)[0])
    five = fx_menu.stock_vector(None, key)[2]
    changed = [i for i, (a, b) in enumerate(zip(derived.paths, five.paths)) if a.serialize() != b.serialize()]
    assert len(derived.paths) == len(five.paths) and len(changed) == 1
    six = fx_menu.stock_vector(None, fx_menu.DIGIT_SIX)[2].paths[1]
    assert bytes(derived.paths[changed[0]].segments) == bytes(six.segments)


# ---------------- page structure ----------------
def test_film_effects_page_holds_the_requested_controls_and_no_recipes():
    (label, icon, items), = fx_menu.PAGES
    assert label == 'FILM EFFECTS' and icon == 'grain'
    assert [item[0] if not isinstance(item[0], int) else item[1] for item in items] == ['GRAIN EFFECT', 'HALATION EFFECT', 'COLOR CHROME EFFECT', 'COLOR CHROME FX BLUE', 'CLARITY', 'LIGHT LEAKS']   # M47: CLARITY; M55 correction: LIGHT LEAKS
    grain, halation = (dict((row[1], row[2]) for row in group[1]) for group in items[:2])
    assert grain == {'ROUGHNESS': ('OFF', 'WEAK', 'STRONG'), 'SIZE': ('SMALL', 'LARGE')}
    assert halation['STRENGTH'] == ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA')   # M47: ULTRA
    assert halation['COLOR'] == ((0, 'WARM'), (2, 'NEUTRAL'), (1, 'RED'))
    assert dict(zip(('WARM', 'RED', 'NEUTRAL'), range(3))) == {name: key for key, name in halation['COLOR']}


# ---------------- right alignment ----------------
@pytest.mark.parametrize('label', ['OFF', 'WEAK', 'STRONG', 'SMALL', 'LARGE', 'MEDIUM', 'WARM', 'NEUTRAL', 'RED'])
def test_value_shift_lands_on_stock_edge(label):
    extents = json.loads(fx_menu.VALUE_EXTENTS.read_text())
    units = fx_menu.value_shift(label)
    assert int(units * fx_menu.LAYOUT_TO_SCREEN) + extents['right_edges'][label] == extents['stock_value_edge']


def test_rendered_values_end_within_a_pixel_of_stock():
    alignment = RESULTS['alignment']
    assert alignment['stock_edge'] == 651
    assert all(abs(edge - alignment['stock_edge']) <= 2 for edge in alignment['value_edges'].values())


# ---------------- recorded behavior ----------------
@pytest.mark.parametrize('name', ['tabs', 'play', 'persist-a', 'persist-b', 'cancel'])
def test_final_runs_completed(name):
    assert RESULTS[name]['failure'] is None


def test_pages_set_values_and_save_them():
    a = RESULTS['persist-a']
    assert a['values'] == [2, 1, 2, 1, 1, 2] and a['save_status'] == 0 and a['saves'] > 0 and a['halt'] == 'supply-off'


def test_relocation_keeps_photographic_output_identical():
    assert RESULTS['pixels']['persist_a_vs_m44_persist_a'] == 0


def test_cold_boot_restores_and_shoots_identically():
    b = RESULTS['persist-b']
    assert b['load_status'] == 0 and b['values'] == [2, 1, 2, 1, 1, 2] and b['saves'] == 0
    assert RESULTS['pixels']['persist_b_vs_persist_a'] == 0


def test_back_cancels_without_saving():
    c = RESULTS['cancel']
    assert c['values'] == [0] * 6 and c['saves'] == 0
