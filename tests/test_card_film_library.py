# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 10: card film discovery, lifetime, capacity and storage, replayed from recorded fresh boots."""
import json
from pathlib import Path

import pytest

RUNS = Path(__file__).resolve().parents[1] / 'reports/custom-run'


def recorded(name):
    path = RUNS / name
    if not path.exists():
        pytest.skip(f'{name} has not been produced')
    return json.loads(path.read_text())


def discovery():
    return recorded('discovery10.json')


PAIRS = ('same_200', 'same_201', 'same_203', 'jake_names_200', 'jake_recipe', 'jake_recipe_missing_film', 'duplicate_keeps_200', 'mixed_keeps_200',
         'corrupt_keeps_201', 'reload_20_then_200', 'switch_then_200', 'c3_after_cold_boot', 'recipe_names_card_film', 'c3_file_gone_is_provia',
         'recipe_film_gone_is_plain_slot', 'c3_file_back', 'recipe_file_back')


@pytest.mark.parametrize('pair', PAIRS)
def test_discovery_and_lifetime_equal_their_references(pair):
    row = discovery()['pairs'][pair]
    assert row['pixels'] == 0, row


def run(name):
    row = discovery()['runs'][name]
    assert row['failure'] is None, row['failure']
    return row


def test_old_names_load_in_their_id_slots():
    row = run('dd-same-200')
    assert row['card_valid'] == 0b1011 and row['directory']['claimed'] == 0b1011 and row['directory']['seen'] == 3


def test_duplicates_both_stay_out():
    row = run('dd-dup')
    assert row['directory']['duplicates'] == 2 and row['card_valid'] == 0b0001


def test_other_names_and_ids_beyond_capacity_are_counted():
    directory = run('dd-mixed')['directory']
    assert (directory['seen'], directory['ignored'], directory['beyond'], directory['candidates']) == (7, 3, 2, 2)


def test_a_corrupt_film_leaves_its_slot_empty():
    assert run('dd-corrupt')['card_valid'] == 0b0010


def test_the_walk_bound_is_64_entries():
    directory = run('dd-crowd')['directory']
    assert directory['status'] == -1 and directory['seen'] == 64 and run('dd-crowd')['card_valid'] == 0


def test_without_a_card_the_load_waits_and_the_menu_answers():
    row = run('dd-nocard')
    assert row['loads'] == 0 and row['gate']['reason'] == 1 and row['gate']['waits'] > 0 and row['menu_reopened']


def test_empty_and_absent_folders_load_nothing():
    for name in ('dd-empty', 'dd-nofolder'):
        row = run(name)
        assert row['directory']['status'] == 6 and row['card_valid'] == 0 and row['menu_reopened'], name


def test_twenty_reloads_find_the_same_films_and_release_the_card():
    reloads = run('dd-reload')['reloads']
    assert len(reloads) == 20
    assert [r['loads'] for r in reloads] == list(range(2, 22))
    assert all(r['card_valid'] == 0b1011 and r['claimed'] == 0b1011 and not r['busy'] and r['state'] == 0 for r in reloads)


def test_a_missing_card_film_falls_back_and_the_slot_keeps_it():
    gone, back = run('lc-gone'), run('lc-back')
    # ID 202 is absent (the card keeps film 200); fx_film_fallback writes PROVIA, code 0, to current settings.
    assert not gone['card_valid'] & 0b0100 and gone['film_after'] == 0
    assert back['film_after'] == 26 and back['card_valid'] == 0b0100


@pytest.mark.parametrize('name', ('cap16-215', 'cap16-200', 'cap16-save', 'cap16-boot'))
def test_sixteen_card_films_load(name):
    row = json.loads((RUNS / name / 'run.json').read_text()) if (RUNS / name / 'run.json').exists() else pytest.skip(name)
    assert row['failure'] is None and row['loaded']['card_valid'] == 0xffff and row['loaded']['directory']['claimed'] == 0xffff


def test_value_39_survives_a_cold_boot_in_a_slot():
    boot = json.loads((RUNS / 'cap16-boot/run.json').read_text())
    assert boot['store']['readback']['film'] == 39


def test_loading_card_films_writes_nothing_to_the_card():
    result = recorded('readonly10.json')
    assert result['deterministic'] and all(result['unchanged'].values()) and len(result['unchanged']) == 2


def test_a_power_cut_in_an_effects_save_leaves_one_whole_record():
    result = recorded('storage10.json')
    assert len(result['cuts']) == 10
    assert result['generations_seen'] == [30, 31]
    for cut, row in result['cuts'].items():
        assert row['cut_failure'] is None and row['boot_failure'] is None and row['load_status'] == 0, cut
        assert row['generation'] in (30, 31) and row['photos'] == 1, cut
        if row['generation'] == 30:
            assert result['pixels_vs_first'][cut] == 0, cut
