# SPDX-License-Identifier: GPL-2.0-or-later
"""Board checkpoints: the recorded emulator qualification (reports/checkpoint_qualify.py). Host-fake refusal tests are in test_board_checkpoint_host.py."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/checkpoint-qualify'


# Recorded emulator qualification. Each file comes from a fresh process that booted the board.

def recorded(name):
    path = RUNS / name / 'qualify.json'
    if not path.exists():
        pytest.skip(f'reports/checkpoint_qualify.py {name} has not been run')
    result = json.loads(path.read_text())
    assert result['failure'] is None, result['failure']
    return result


# One set per build: milestone 09's final build and milestone 10's.
SETS = {'m09': ('q-final', 'b-final', 'x-final'), 'm10': ('q-m10', 'b-m10', 'x-m10')}
parametrized = pytest.mark.parametrize('build', sorted(SETS))


@parametrized
def test_restored_legs_equal_the_fresh_leg(build):
    FULL, BOOT, IMPORT = SETS[build]
    result = recorded(FULL)
    assert len(result['determinism']) == 4
    for name, row in result['determinism'].items():
        assert row['state_equal'] and row['photos_equal'] and row['screens_equal'] and row['store_equal'], name
    assert result['c3']['photos'], 'the C3 legs must save a photo'


CONTROLS = ('iso', 'wb_shift', 'auto_iso_preset', 'film', 'c3_recipe', 'nested_menu', 'saved_slot', 'card_file', 'timer', 'pending_shot', 'key_held')


@parametrized
def test_every_negative_control_changed_state_and_was_undone(build):
    FULL, BOOT, IMPORT = SETS[build]
    controls = recorded(FULL)['controls']
    assert sorted(controls) == sorted(CONTROLS)
    for name, row in controls.items():
        assert 'failure' not in row, (name, row.get('failure'))
        assert row['changed'], f'{name}: the mutation changed nothing, so the control proves nothing'
        assert row['restored_equal'] and row['probe_equal'], name
    assert 'card' in controls['card_file']['changed']
    assert controls['card_file']['card_tree_after_restore'] < controls['card_file']['card_tree_before_restore']
    assert controls['key_held']['host_pressed']
    assert 'ticks' in controls['timer']['changed']


@parametrized
def test_corruption_disposal_and_held_keys_are_caught(build):
    FULL, BOOT, IMPORT = SETS[build]
    summary = recorded(FULL)['summary']
    assert summary['detects_corruption'] and summary['disposed_refused'] and summary['held_refused']
    assert summary['portable_same_board']


@parametrized
def test_independent_boots_reach_the_same_installed_state(build):
    FULL, BOOT, IMPORT = SETS[build]
    full, boot = recorded(FULL), recorded(BOOT)
    assert full['installed']['digest'] == boot['installed']['digest']
    assert full['boot']['code_bytes'] == boot['boot']['code_bytes']


@parametrized
def test_a_portable_checkpoint_restores_in_another_process(build):
    FULL, BOOT, IMPORT = SETS[build]
    result = recorded(IMPORT)
    assert result['import']['equal'], result['import']['differences']
    assert result['import']['probe_equal']
