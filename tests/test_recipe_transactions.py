# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 09: fault simulation at each recall stage, and the fresh-boot regression of the final build. Replays recorded runs."""
import json
from pathlib import Path

import pytest

RUNS = Path(__file__).resolve().parents[1] / 'reports/custom-run'
FINAL_CODE_BYTES = 268640


def recorded(name):
    path = RUNS / name
    if not path.exists():
        pytest.skip(f'{name} has not been produced')
    return json.loads(path.read_text())


def test_stage_zero_completes_so_later_rollbacks_come_from_the_injection():
    row = recorded('fail-f9b.json')['f9b-stage0']
    assert row['failure'] is None
    assert row['result']['complete'] == 1 and row['result']['rolled_back'] == 0
    assert isinstance(row['pixels'], int) and row['pixels'] != 0, 'the full recipe must shoot and differ from the plain slot, or the comparison proves nothing'


@pytest.mark.parametrize('stage', range(1, 8))
def test_a_failure_at_every_stage_leaves_the_plain_stock_slot(stage):
    row = recorded('fail-f9b.json')[f'f9b-stage{stage}']
    assert row['failure'] is None
    assert row['result']['rolled_back'] == 1 and row['result']['complete'] == 0 and row['result']['accepted'] == 0
    assert row['readback_equal'] and row['profile_equal'] and row['live_equal'] and row['presets_equal']
    assert row['pixels'] == 0
    assert row['menu_reopened']


def test_final_build_regression():
    results = {name: value for name, value in recorded('regress-r9.json').items() if name != 'hashes'}
    assert len(results) == 16
    for name, value in results.items():
        assert value['pixels'] == 0 and value['failure'] is None and value['menu_reopened'], name


def test_regression_ran_the_final_build():
    for path in sorted(RUNS.glob('r9-*/run.json')):
        assert json.loads(path.read_text())['code_bytes'] == FINAL_CODE_BYTES, path.parent.name
