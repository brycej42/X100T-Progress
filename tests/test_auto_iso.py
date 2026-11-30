# SPDX-License-Identifier: GPL-2.0-or-later
"""Auto ISO and all-or-nothing recall. Static checks read X100T's firmware; the rest replay recorded runs and boot nothing."""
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
TABLE = 0xb58580


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def rows(image, setting):
    at = struct.unpack('<I', bytes(image.read(TABLE + setting * 4, 4)))[0]
    out = []
    while True:
        row = struct.unpack('<4I', bytes(image.read(at + len(out) * 16, 16)))
        if row[:3] == (0xffff, 0xffff, 0xffff):
            return out
        out.append(row)


def report():
    path = RUNS / 'auto.json'
    if not path.exists():
        pytest.skip('reports/auto_compare.py has not been run')
    return json.loads(path.read_text())


def test_preset_key_tables_name_the_p_mode_settings(image):
    for table, first in ((0xabc644, 0x1de), (0xabc05c, 0x1eb), (0xabcba0, 0x1f8)):
        keys = struct.unpack('<3I', bytes(image.read(table + 4 * 33 * 3, 12)))
        assert keys == (first, first + 1, first + 2)
    assert '0xabc644u, 0xabc05cu, 0xabcba0u' in RECIPES


def test_presets_are_in_stocks_custom_copy():
    profiles = (DEV / 'mod/x100t_fx_profiles.c').read_text(encoding='utf8')
    fields = [int(v, 16) for v in re.findall(r'0x1[0-9a-f]{2}', profiles[profiles.index('custom_fields[]'):profiles.index('};', profiles.index('custom_fields[]'))])]
    assert all(key in fields for key in (0x1de, 0x1df, 0x1e0, 0x1eb, 0x1ec, 0x1ed, 0x1f8, 0x1f9, 0x1fa))


def test_code_tables_give_the_inputs_the_recipe_tables_use(image):
    base = rows(image, 0x1d7)
    assert [(row[0], row[2]) for row in base[:16]] == [(code, 25 - code) for code in range(16)]
    assert [(row[0], row[2]) for row in rows(image, 0x1e4)] == [(4, 5), (0, 4), (1, 3), (2, 2), (3, 1)]
    assert [(row[0], row[2]) for row in rows(image, 0x1f1)] == [(code, 14 - code) for code in range(15)]


def test_recipe_vocabulary_is_what_stocks_popups_offer():
    def table(name):
        body = RECIPES[RECIPES.index(name):RECIPES.index('{0, 0}', RECIPES.index(name))]
        return [(int(a), int(b)) for a, b in re.findall(r'\{(\d+), (\d+)\}', body)]
    assert table('auto_bases[]') == [(n, i) for n, i in zip((200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 6400), range(10, 26))]
    assert table('auto_maximums[]') == [(400, 1), (800, 2), (1600, 3), (3200, 4), (6400, 5)]
    assert table('auto_shutters[]') == [(4, 0), (8, 1), (15, 2), (30, 3), (40, 4), (60, 5), (80, 6), (100, 7), (125, 8)]


def test_stock_popups_were_swept():
    def applied(field):
        out = {}
        for row in json.loads((TRACE / f'auto-{field}' / 'auto.json').read_text()):
            if row['key'].startswith('ROW') and row['reached'] and row['key'] != 'ROW21':
                calls = [call for call in row['calls'] if call['name'] == 'apply_setting']
                out[int(row['key'][3:])] = (calls[-1]['r1'] if calls else None, row['words'])
        return out
    base = applied('base')
    assert sorted(base) == list(range(16)) and all(words['iso_limit'] == 25 - row for row, (_, words) in base.items())
    shutter = applied('shutter')
    assert sorted(shutter) == list(range(9)) and all(words['slow_limit'] == 8 - row for row, (_, words) in shutter.items())
    assert [applied('max')[row][1]['iso'] for row in range(5)] == [5, 4, 3, 2, 1]


def test_recipes_equal_stock_menus():
    for name, pair in report()['pairs'].items():
        assert pair['state_equal'], name
        assert pair['same_failure'], name
        if pair['pixels'] is not None:
            assert pair['pixels'] == 0, name
        if pair['panel'] is not None:
            assert pair['panel'] == 0, name


def test_refused_recipes_leave_the_stock_slot():
    rows = report()['rows']
    for name in ('a-r6', 'a-k2', 'a-k7'):
        result = rows[name]['result']
        assert result['accepted'] == 0 and result['complete'] == 0, name
    assert rows['a-r6']['code'] == rows['a-stock']['code'] and rows['a-r6']['film'] == rows['a-stock']['film']


def test_lifetime():
    checks, rows = report()['checks'], report()['rows']
    assert checks['cancel_vs_none'] == 0
    assert checks['cold_state_equal']
    assert tuple(checks['manual_after_auto']) == (14, 13)
    assert rows['a-r5']['code'] == 11 and rows['a-r5']['presets']['maximum'] == [2, 4, 0]
    assert rows['a-cold-recall']['presets']['base'] == [15, 15, 15]


def test_milestone_08_regression_on_the_final_build():
    path = RUNS / 'regress8.json'
    if not path.exists():
        pytest.skip('reports/regress_compare.py has not been run')
    results = {name: value for name, value in json.loads(path.read_text()).items() if name != 'hashes'}
    assert len(results) == 14
    for name, value in results.items():
        assert value['pixels'] == 0 and value['failure'] is None and value['menu_reopened'], name
