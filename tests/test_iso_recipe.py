# SPDX-License-Identifier: GPL-2.0-or-later
"""Manual ISO in recipes. Static checks read X100T's firmware; the rest replay recorded emulated runs and boot nothing."""
import json
from pathlib import Path
import re
import struct

import pytest

from x100t_dev import stock_image

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
TRACE = DEV / 'reports/iso-trace'
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text(encoding='utf8')
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text(encoding='utf8')
TABLE = 0xb58580
# Display number, table row, profile code and input, as selected on stock (reports/iso-trace/sweep-d).
MANUAL = {100: (7, 10, 8), 200: (8, 11, 10), 250: (9, 12, 11), 320: (10, 13, 12), 400: (11, 14, 13), 500: (12, 15, 14), 640: (13, 16, 15), 800: (14, 17, 16), 1000: (15, 18, 17), 1250: (16, 19, 18),
          1600: (17, 20, 19), 2000: (18, 21, 20), 2500: (19, 22, 21), 3200: (20, 23, 22), 4000: (21, 24, 23), 5000: (22, 25, 24), 6400: (23, 26, 25), 12800: (25, 28, 27), 25600: (26, 29, 28), 51200: (27, 30, 29)}


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def iso_rows(image):
    at = struct.unpack('<I', bytes(image.read(TABLE + 0x1ce * 4, 4)))[0]
    rows = []
    for index in range(80):
        row = struct.unpack('<4I', bytes(image.read(at + index * 16, 16)))
        if row[:3] == (0xffff, 0xffff, 0xffff):
            return rows
        rows.append(row)
    raise AssertionError('no end row')


def report():
    path = RUNS / 'iso.json'
    if not path.exists():
        pytest.skip('reports/iso_compare.py has not been run')
    return json.loads(path.read_text())


def test_code_table_is_the_generic_one_and_matches_every_menu_value(image):
    rows = iso_rows(image)
    assert len(rows) == 31
    for number, (row, code, value) in MANUAL.items():
        assert rows[row][0] == code and rows[row][2] == value
    for number in (200, 1600, 6400, 12800, 25600, 51200):
        assert rows[MANUAL[number][0]][3] == number


def test_recipe_table_is_exactly_the_stock_menu():
    pairs = [(int(a), int(b)) for a, b in re.findall(r'\{(\d+), (\d+)\}', RECIPES[RECIPES.index('iso_values[]'):RECIPES.index('{0, 0}', RECIPES.index('iso_values[]'))])]
    assert pairs == [(number, value[2]) for number, value in MANUAL.items()]


def test_sweep_selected_each_row_and_left_those_words():
    rows = {row['position']: row for row in json.loads((TRACE / 'sweep-d/sweep.json').read_text())}
    cursors = dict(zip(sorted(MANUAL, reverse=True), [0, 1, 2] + list(range(3, 19))))
    cursors[100] = 19
    for number, cursor in cursors.items():
        assert rows[cursor]['words']['iso'] == MANUAL[number][2], number
    assert [rows[cursor]['words']['iso'] for cursor in (21, 22, 23)] == [2, 3, 4]


def test_no_per_mode_setting_has_a_table_so_stock_uses_the_generic_one(image):
    for setting in (0x1d0, 0x1d1, 0x1d3, 0x1d4):
        assert struct.unpack('<I', bytes(image.read(TABLE + setting * 4, 4)))[0] == 0


def test_save_routine_uses_key_table_and_generic_setting(image):
    assert [image.u32(at) for at in (0x91531c, 0x915320, 0x915330)] == [0xe30c3dbc, 0xe34030ab, 0xe30001ce]
    keys = struct.unpack('<48I', bytes(image.read(0xabcdbc, 192)))
    assert [keys[mode] for mode in (0, 29, 31, 32, 33, 34, 35, 36)] == [0x1d0] * 8 and keys[44] == 0x1d4


def test_true_input_setter_writes_iso_and_the_old_fact_writes_film(image):
    assert image.u32(0x9013d0) == 0xe5834084
    assert '#define ISO_LIVE_WORD 0xca2788u' in RECIPES
    assert image.u32(0x903264) == 0xe5834088


def test_apply_step_runs_iso_before_dynamic_range(image):
    def target(at):
        word = image.u32(at)
        offset = word & 0xffffff
        offset -= (offset & 0x800000) << 1
        return at + 8 + offset * 4
    assert target(0x107dea8) == 0x90c8bc and target(0x107deb0) == 0x90cc04


def test_profile_handlers_are_one_byte_at_documented_offsets(image):
    assert image.u32(0x8ae2e0) == 0xe5d33f46
    assert image.u32(0x8a63ec) == 0x15d000db
    assert image.u32(0x8a63dc) == 0x03a0000b


def test_menu_state_routine_is_not_called_from_the_tick_in_a_normal_build():
    tick = SETTINGS[SETTINGS.index('static void read_back(void)'):SETTINGS.index('void fx_settings_tick(void)')]
    guarded = tick[tick.index('#ifdef FX_DR_ROW_DIAGNOSTICS'):tick.index('#endif')]
    assert 'MENU_ROW_STATE' in guarded and 'MENU_ROW_STATE' not in tick.replace(guarded, '')


def test_recall_writes_as_stock_copy_does(image):
    assert 'SET_CURRENT_VALUE' not in RECIPES
    assert '#define PROFILE_FLUSH 0x8a2c7cu' in RECIPES
    word = image.u32(0x8b4df4)
    offset = word & 0xffffff
    offset -= (offset & 0x800000) << 1
    assert 0x8b4df4 + 8 + offset * 4 == 0x8a2c7c


def test_stock_rule_table_recorded():
    rows = {number: json.loads((RUNS / f'i-s{number}/run.json').read_text())['store']['iso']['dr_rows'] for number in (100, 200, 250, 320, 400, 500, 640, 800, 1600)}
    assert all(rows[number] == [0, 0, 2, 2] for number in (100, 200, 250, 320))
    assert all(rows[number] == [0, 0, 0, 2] for number in (400, 500, 640))
    assert all(rows[number] == [0, 0, 0, 0] for number in (800, 1600))


def test_stock_keeps_dr_stored_and_steps_the_effective_one():
    log = [row.split() for row in (TRACE / 'dr-d.log').read_text().splitlines() if row.startswith('iso-row')]
    effective = {int(iso): int(dr) for _, iso, dr in log}
    assert [effective[value] for value in (18, 17, 16)] == [3, 3, 3]
    assert [effective[value] for value in (15, 14, 13)] == [2, 2, 2]
    assert [effective[value] for value in (12, 11, 10, 8)] == [1, 1, 1, 1]


def test_recipe_state_equals_stock_for_every_pair():
    pairs = report()['pairs']
    assert pairs
    for name, pair in pairs.items():
        assert pair['state_equal'], name
        assert pair['same_failure'], name


def test_recipe_pixels_and_menu_panel_equal_stock():
    for name, pair in report()['pairs'].items():
        if pair['pixels'] is not None:
            assert pair['pixels'] == 0, name
        if isinstance(pair['panel'], int):
            assert pair['panel'] == 0, name


def test_controls_can_fail():
    checks = report()['checks']
    assert checks['control_dr_pixels'] > 1000000 and checks['control_L100_pixels'] > 1000000
    rows = report()['rows']
    assert rows['i-s200']['exif'] == 200 and rows['i-s1600']['exif'] == 1600


def test_lifetime_comparisons():
    checks = report()['checks']
    for name in ('cancel_vs_none', 'corrupt_vs_stock', 'gone_vs_stock', 'cold_vs_recall', 'cold_twice', 'cold_recall_vs_recall', 'restored_vs_recall', 'quick_vs_select', 'r131_vs_r1', 'r313_vs_r3', 'invalid_vs_stock', 'saved_vs_recall'):
        assert checks[name] == 0, name


def test_repeat_boots_are_identical_files():
    assert len(set(report()['repeat'])) == 1 and len(report()['repeat']) == 3


def test_status_rules():
    rows = report()['rows']
    assert rows['k-r4']['complete'] == 1 and rows['k-r4']['accepted'] == rows['k-r4']['requested']
    # k-r2 was recorded before all-or-nothing recall: ISO applied, DR refused. Milestone 08 replaces that with a rollback, in test_auto_iso.py.
    assert rows['k-r2']['complete'] == 0
    assert rows['k-alone1']['complete'] == 1 and rows['k-alone2']['partial'] == 1 and rows['k-alone2']['complete'] == 0
    assert rows['k-e7']['partial'] == 1 and rows['k-e7']['complete'] == 0
