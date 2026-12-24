# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 2 (X100T_M86_TEST_INVENTORY.md): the ten nodes removed between the M84 and M85 final regressions each
have a recorded disposition, none is an accidental removal, every named replacement still exists with the claimed
parametrization, and the removed functions are gone from their file. Host only; reads source text, never imports the
test modules it checks."""
import ast
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
AUDIT = json.loads((DEV / 'reports/m86_tools/removed_tests.json').read_text(encoding='utf-8'))
RATIOS = ['17:6', '2.35:1', '4:3', '5:4', '65:24', '7:6']


def functions(rel):
    tree = ast.parse((DEV / rel).read_text(encoding='utf-8'))
    return {n.name: [ast.unparse(d) for d in n.decorator_list] for n in tree.body if isinstance(n, ast.FunctionDef)}


def test_exactly_ten_removed_nodes_are_accounted_for():
    nodes = [r['node'] for r in AUDIT['removed']]
    assert len(nodes) == len(set(nodes)) == 10
    assert all(n.startswith('tests/test_m84_framing.py::') for n in nodes)
    assert {r['disposition'] for r in AUDIT['removed']} <= set(AUDIT['dispositions']) - {'accidental'}
    assert not any(r['coverage_reduced'] for r in AUDIT['removed'])


def test_removed_functions_are_absent_and_kept_ones_present():
    now = functions('tests/test_m84_framing.py')
    for r in AUDIT['removed']:
        assert r['node'].split('::')[1].split('[')[0] not in now, r['node']
    assert {n for n in now if n.startswith('test')} == {'test_stock_table_holds_the_live_view_clips', 'test_framing_is_opt_in'}


def test_every_replacement_exists():
    for r in AUDIT['removed']:
        for target in r['replacement'].split(' and '):
            rel, name = target.split(' ')[0].split('::')
            base = name.split('[')[0]
            assert base in functions(rel), target


def test_the_renamed_parametrization_covers_the_same_six_ratios():
    renamed = [r for r in AUDIT['removed'] if '[' in r['node']]
    assert sorted(r['node'].split('[')[1][:-1] for r in renamed) == RATIOS
    assert sorted(r['replacement'].split('[')[1][:-1] for r in renamed) == RATIOS
    decorators = functions('tests/test_m85_framing.py')['test_an_added_ratio_frames_only_the_three_two_entries']
    assert decorators == ["pytest.mark.parametrize('name', sorted(RATIOS))"]
