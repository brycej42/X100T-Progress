# SPDX-License-Identifier: GPL-2.0-or-later
"""Nested effect menus: native navigation, JPEG effect, persistence, card failures and stock regressions."""
import json
from pathlib import Path
import struct

import pytest

from x100t_dev import fx_menu, hook_verify, nested_menu_run, still_effects, stock_image

DEV = hook_verify.ROOT / '.tools/x100t-dev'
F = DEV / 'reports/nested-final'
OFF_BYTES = 1268221


def run(name):
    return json.loads((F / name / 'run.json').read_text())


@pytest.fixture(scope='module')
def compare():
    return json.loads((F / 'compare.json').read_text())


def test_menu_shape_is_two_parents_and_two_rows():
    assert [(label, [kid[1] for kid in kids]) for label, _, kids in fx_menu.GROUPS] == [('GRAIN EFFECT', ['ROUGHNESS', 'SIZE']), ('HALATION EFFECT', ['STRENGTH', 'COLOR', 'SIZE'])]   # M47: halation SIZE
    assert [row[1] for row in fx_menu.SINGLE] == ['COLOR CHROME EFFECT', 'COLOR CHROME FX BLUE']
    assert all(row[2] == ('OFF', 'WEAK', 'STRONG') for row in fx_menu.SINGLE)


def test_every_row_has_its_own_icon_and_none_is_stock_noise_reduction():
    names = [icon for _, icon, _ in fx_menu.GROUPS] + [row[3] for row in fx_menu.SINGLE]
    blobs = [(fx_menu.ICONS / f'{name}.gvff').read_bytes() for name in names]
    assert len(set(blobs)) == 4 and all(blob[:4] == b'GVFF' and blob[8:12] == bytes.fromhex('02000100') for blob in blobs)


def test_hook_sites_are_stock():
    image = stock_image.load('x100t-111')
    assert image.u32(still_effects.TRANSLATE) == still_effects.TRANSLATE_WORD
    for site, target in ((still_effects.EVENT_SITE, still_effects.MENU_EVENT), (still_effects.ROW_SITE, still_effects.ROW_DRAW)):
        assert image.u32(site) == struct.unpack('<I', still_effects.bl(site, target))[0]


@pytest.mark.parametrize('name,values', nested_menu_run.GRID.items())
def test_native_keys_reach_the_requested_values(name, values):
    report = run(name)
    assert report['failure'] is None and tuple(report['store']['values']) == values
    assert report['store']['menu'][2:4] == [4, 4] and report['store']['menu'][1] == 1 and report['store']['menu'][0] == 0


@pytest.mark.parametrize('key', ['off', 'back', 'g11', 'h10', 'h20', 'h30', 'h31', 'h32', 'c2', 'b2', 'all'])
def test_nested_pixels_equal_the_flat_rows_checked_against_the_engine(compare, key):
    assert compare[f'{key}_vs_flat'] == 0


@pytest.mark.parametrize('name', ['g10', 'g20', 'g11', 'g21', 'h10', 'h20', 'h30', 'h31', 'h32', 'c1', 'c2', 'b1', 'b2', 'all'])
def test_every_selection_changes_the_jpeg(compare, name):
    assert compare[f'{name}_vs_off'] > 0


@pytest.mark.parametrize('pair', ['g10_vs_g20', 'g10_vs_g11', 'g20_vs_g21', 'h10_vs_h20', 'h20_vs_h30', 'h30_vs_h31', 'h30_vs_h32', 'h31_vs_h32', 'c1_vs_c2', 'b1_vs_b2', 'c2_vs_b2'])
def test_sibling_choices_differ(compare, pair):
    assert compare[pair] > 0


def test_back_cancels_at_every_level():
    store = run('back')['store']
    assert store['values'] == [0] * 6 and store['saves'] == 0 and store['menu'][0] == 0


def test_cold_boot_restores_and_shoots_the_same_pixels_without_the_menu(compare):
    first, second = run('persist-a'), run('persist-b')
    assert first['halt']['kind'] in ('supply-off', 'stock-halt')
    assert second['store']['load_status'] == 0 and second['store']['values'] == first['store']['values'] == [2, 1, 2, 1, 1, 2]
    assert second['store']['saves'] == 0 and compare['cold_boot_vs_first'] == 0


def test_red_override_on_acros_and_default_stays_monochrome(compare):
    assert compare['acros-warm'] == [128, 128, 1]
    low, high, color = compare['acros-red']
    assert color == 2 and low < 128 < high


@pytest.mark.parametrize('kind', ['magic', 'version', 'checksum', 'garbage', 'range', 'short0', 'short16', 'short43'])
def test_damaged_file_gives_stock_processing_and_is_not_rewritten(kind):
    report = run(f'bad-{kind}')
    store = report['store']
    assert store['load_status'] >= 0xfffffffe and store['values'] == [0] * 6 and store['saves'] == 0
    assert report['photos'][-1]['bytes'] == OFF_BYTES


def test_missing_card_fails_safely():
    report = run('no-card')
    assert report['failure'] is None and report['store']['load_status'] == 2 and report['store']['save_status'] == 2


def test_full_card_fails_safely():
    report = run('full')
    assert report['failure'] is None and report['store']['save_status'] == 3 and report['store']['state'] == 0


def test_camera_memory_with_another_card_starts_off():
    report = run('other-card')
    assert report['store']['load_status'] == 6 and report['store']['values'] == [0] * 6 and report['photos'][-1]['bytes'] == OFF_BYTES


def test_removing_the_card_powers_stock_down():
    assert 'supply off' in run('eject')['eject']


@pytest.mark.parametrize('cut,values', [(0, [2, 1, 2, 1, 1, 2]), (100_000, [2, 1, 2, 1, 1, 2]), (300_000, [2, 1, 2, 1, 1, 2]), (600_000, [0] * 6), (1_000_000, [0, 1, 2, 1, 1, 2]), (5_000_000, [0, 1, 2, 1, 1, 2])])
def test_power_cut_during_a_save_gives_old_new_or_off_never_partial(cut, values):
    assert run(f'boot-cut{cut}')['store']['values'] == values


def test_version_1_is_still_read():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert '#define MAGIC_V1 0x31535846u' in source and '#define V1_BYTES 44' in source


def test_flat_era_file_still_loads():
    report = json.loads((DEV / 'reports/native2/persist-a/run.json').read_text())
    assert report['store']['values'] == [2, 0, 0, 1, 0, 0]
    assert run('flat-file')['store']['load_status'] == 0 and run('flat-file')['store']['values'] == [2, 0, 0, 1, 0, 0]


def test_half_press_leaves_no_swapped_row():
    report = run('half2')
    assert report['failure'] is None and report['store']['menu'][0] == 0


@pytest.mark.parametrize('name', ['film-q2', 'play3', 'screens2', 'all2', 'back2'])
def test_stock_hooks_stay_in_place(name):
    report = run(name)
    assert report['failure'] is None and report['hooks'] and all(report['hooks'].values())


def test_screen_session_ends_on_the_chosen_values():
    assert run('screens2')['store']['values'] == [1, 0, 3, 1, 2, 2]


def test_stock_playback_refusal_is_not_the_mod():
    assert 'prefix 0xe1' in run('play-stock')['failure'] and 'prefix 0xe1' in run('play2')['failure']
