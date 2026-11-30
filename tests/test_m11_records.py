# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 11 records: crash isolation, fresh-card saves, directory bound, sixteen-slot icons, stress and SD faults.
Replays recorded fresh boots; boots nothing."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'


def recorded(path):
    path = DEV / path
    if not path.exists():
        pytest.skip(f'{path} has not been produced')
    return json.loads(path.read_text())


def run(name):
    return recorded(f'reports/custom-run/{name}/run.json')


def test_the_crash_needs_uninterrupted_host_state():
    s = recorded('reports/m11-crash/summary.json')
    assert s['solo_crash_instruction'] == s['p2_crash_instruction'] == 22_260_550_000
    assert s['wait92']
    assert '03fa38dd9c48ade6' in s['chainw']['first'] and '03fa38dd9c48ade6' in s['selfrestore2']['first']
    assert s['chainw']['last'].startswith('i=') and s['chain2']['last'].startswith('i=')
    assert s['selfrestore2']['last'] == s['chainr']['last'] == s['run']['last'] == 'survived'
    assert 'equal=True' in s['run']['first']


@pytest.mark.parametrize('name', ('fc-blank-weak', 'fc-fujimod-weak', 'fc-films-weak', 'fc-recipes-weak'))
def test_a_first_save_on_fresh_media_creates_the_record_and_closes_the_menu(name):
    saved, boot = run(name)['store'], run(f'{name}-boot')['store']
    assert saved['saves'] == 1 and saved['save_status'] == 0 and saved['generation'] == 1
    assert saved['menu'][0] == 0 and saved['menu'][2] == saved['menu'][3]
    assert boot['generation'] == 1 and boot['load_status'] == 0 and boot['values'][0] == 1


def test_an_unchanged_choice_or_a_cancel_saves_nothing():
    for name in ('fc-blank-noop', 'fc-blank-cancel'):
        store = run(name)['store']
        assert store['saves'] == 0 and store['menu'][0] == 0, name


def test_two_first_saves_alternate_files():
    assert run('fc-blank-twice')['store']['saves'] == 2
    boot = run('fc-blank-twice-boot')['store']
    assert boot['generation'] == 2 and boot['source'] == 1 and boot['values'][0] == 2


@pytest.mark.parametrize('name, seen', (('sc-crowd66', 68), ('sc-crowd300', 302)))
def test_crowded_folders_no_longer_hide_films(name, seen):
    loaded = run(name)['loaded']
    assert loaded['directory']['status'] == 6 and loaded['directory']['seen'] == seen and loaded['card_valid'] == 0b11


def test_sixteen_slot_icons_differ_on_every_surface():
    surfaces = recorded('reports/m11-icon-surfaces.json')
    assert len(surfaces) == 7 and all(row['distinct'] == 16 for row in surfaces.values())
    for value in range(24, 40):
        assert run(f'ic16-{value}')['failure'] is None


def test_stress_patterns_end_on_the_right_image():
    summary = recorded('reports/m11-stress/summary.json')
    assert len(summary) == 5 and sum(row['switches'] for row in summary.values()) == 117
    assert all(row['pixels'] == 0 for row in summary.values())


def test_the_sd_fault_stops_at_stocks_buffer_port_read():
    fault = recorded('reports/m11-sd/f1/fault.json')
    assert fault['error'] == 'SD PIO without request'
    assert fault['registers'][0][0] == '0x97dedc'
    assert fault['card']['fault_history'][0]['command'] == 18


@pytest.mark.parametrize('cut, generation', ((0, 0), (300_000, 0), (1_000_000, 1), (2_000_000, 1), (5_000_000, 1)))
def test_a_cut_during_the_first_save_leaves_nothing_or_the_whole_record(cut, generation):
    boot = run(f'fcut{cut}-boot')['store']
    assert run(f'fcut{cut}-boot')['failure'] is None
    assert boot['generation'] == generation and boot['verify_fails'] == 0
    assert boot['values'][0] == generation   # Weak (1) only when the record is whole
