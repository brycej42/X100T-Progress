# SPDX-License-Identifier: GPL-2.0-or-later
"""Native recipe groups and card film sources. Static checks against X100T's firmware, and the emulated results on disk."""
import json
from pathlib import Path
import struct

import pytest

from x100t_dev import film_sources, stock_image

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text(encoding='utf8')
TABLE = 0xb58580


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def rows(image, setting):
    at = struct.unpack('<I', bytes(image.read(TABLE + setting * 4, 4)))[0]
    out = []
    for index in range(80):
        row = struct.unpack('<4I', bytes(image.read(at + index * 16, 16)))
        if row[:3] == (0xffff, 0xffff, 0xffff):
            return out
        out.append(row[:3])
    raise AssertionError('no end row')


def run(name):
    path = RUNS / name / 'run.json'
    if not path.exists():
        pytest.skip(f'{name} has not been run')
    return json.loads(path.read_text())


def test_availability_is_the_routine_x70_forwards_to(image):
    # Two forwarders call it on both bodies; this one is the first, in X70's setting_value_is_available position.
    word = image.u32(0x8a1ba4)
    assert word >> 24 == 0xeb
    offset = word & 0xffffff
    offset -= (offset & 0x800000) << 1
    assert 0x8a1ba4 + 8 + offset * 4 == 0x8b5328
    assert '#define SETTING_AVAILABLE 0x8a1b9cu' in RECIPES


def test_record_mode_word_is_stock_store(image):
    # ui_input_set_record_mode: movw/movt r3, 0xca2704, then str r4, [r3].
    words = [image.u32(0x900248 + i * 4) for i in range(3)]
    assert words == [0xe3023704, 0xe34030ca, 0xe5834000]
    assert '#define RECORD_MODE_WORD 0xca2704u' in RECIPES


def test_shift_settings_are_adjacent_pairs_with_stock_tuning_table(image):
    names = json.loads((DEV.parents[1] / 'firmware/x100t/1.11/facts.json').read_text())['facts']['menu_setting_names']['value']
    for wb in ('AUTO', 'CUSTOM', 'KELVIN', 'CLEAR', 'CLOUDY', 'F_LAMP1', 'F_LAMP2', 'F_LAMP3', 'BULB', 'UNDERWATER'):
        assert names[f'UI_SETP_WB_TUNING_B_{wb}'] == names[f'UI_SETP_WB_TUNING_R_{wb}'] + 1
    for setting in (0x1a9, 0x1aa):
        table = rows(image, setting)
        assert [(row[0], row[2]) for row in table] == [(9 - value & 0xffffffff, value & 0xffffffff) for value in range(9, -10, -1)]


def test_kelvin_table_covers_every_recipe_value(image):
    table = rows(image, 0x16d)
    assert sorted(row[2] for row in table) == list(range(31))


def test_sources_fit_jake_film_recipe_limits():
    for row in film_sources.all_rows():
        assert len(row['matrix']) == 9 and len(row['chroma']) == 4 and len(row['bounds']) == 4
        assert len(row['corrections']) == 5 and len(row['gains']) == 5 and len(row['points']) == 28
        assert sum(2 ** e for e in row['segments']) == 256
        assert all(-4096 <= v <= 4095 for v in row['matrix'] + row['chroma'])
        assert 0 <= min(row['points']) and max(row['points']) <= 16383


def test_stock_sources_carry_their_own_gain_table():
    stock = film_sources.stock_rows()
    assert {row['slug']: row['gain_source'] for row in stock}['velvia'] == 4
    assert {row['slug']: row['gain_source'] for row in stock}['provia'] == 0
    assert all(row['gain_source'] == row['value'] + 1 for row in stock if row['value'])


def test_base_card_films_match_stock_on_color_and_mono():
    result = json.loads((RUNS / 'base.json').read_text())
    for slug in ('provia', 'velvia', 'astia', 'classic-chrome', 'pro-neg-hi', 'pro-neg-std', 'monochrome', 'mono-ye', 'mono-r', 'mono-g', 'eterna', 'classic-neg'):
        assert result[slug]['differing'] == 0, slug


def test_preview_leaves_no_shift_behind():
    c3 = run('wb2-c3')['store']['readback']
    assert (c3['red_auto'], c3['blue_auto']) == (7, 8)
    assert (c3['red_daylight'], c3['blue_daylight'], c3['red_kelvin'], c3['blue_kelvin']) == (9, 9, 9, 9)
    cancel = run('wb2-cancel')['store']['readback']
    assert (cancel['wb'], cancel['red_daylight'], cancel['blue_daylight']) == (0, 9, 9)


def test_dynamic_range_follows_stock_menu_rule_in_any_order():
    assert run('x-dr6')['store']['readback']['dr'] == 2
    assert run('x-dr7')['store']['readback']['dr'] == 3
    assert run('x-low6')['store']['readback']['dr'] == 1
    assert run('x-low7')['store']['readback']['dr'] == 1


def test_color_held_on_black_and_white_films():
    for name, film in (('x-mono', 7), ('x-acros', 20)):
        readback = run(name)['store']['readback']
        assert (readback['film'], readback['color'], readback['shadow']) == (film, 0, 1)


def test_recipes_match_stock_screens_in_pixels():
    gate = json.loads((RUNS / 'gate.json').read_text())
    assert all(value == 0 for value in gate.values()), gate
    wb = json.loads((RUNS / 'wb.json').read_text())
    assert wb['dr400_vs_dr200_at_iso'] > 1000000 and wb['shift_effect'] > 1000000


def test_directory_listing_results():
    four = run('d-four')['store']['directory']
    assert four['names'] == ['200.JSN', '201.JSN', '202.JSN', '203.JSN'] and four['status'] == 6
    many = run('d-many')['store']['directory']
    assert (many['seen'], many['kept'], many['refused']) == (11, 8, 3)
    assert run('d-absent')['store']['directory']['seen'] == 0
    assert run('d-nocard')['store']['directory']['status'] == 2
