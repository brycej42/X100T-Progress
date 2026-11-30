# SPDX-License-Identifier: GPL-2.0-or-later
"""Native effect rows: selection, storage, cold boot, and their effect on real JPEGs."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pytest

from x100t_dev import fx_menu, hook_verify, still_effects, stock_image

DEV = hook_verify.ROOT / '.tools/x100t-dev'
N = DEV / 'reports/native2'
R = DEV / 'reports/native'


def load(path):
    return json.loads(Path(path).read_text())


def run(name):
    return load(N / name / 'run.json')


@pytest.fixture(scope='module')
def compare():
    return load(N / 'compare.json')


@pytest.mark.parametrize('key', ['grain_menu_vs_engine', 'all_menu_vs_engine', 'off_menu_vs_stock', 'back_vs_stock', 'cold_boot_vs_first', 'acros_warm_equals_neutral'])
def test_native_paths_match_their_reference_exactly(compare, key):
    assert compare[key] == 0


def test_rows_use_ids_stock_does_not_own():
    assert fx_menu.FIRST_SETTING > 0x33d
    assert [row[1] for row in fx_menu.ROWS] == ['ROUGHNESS', 'SIZE', 'STRENGTH', 'COLOR', 'SIZE', 'COLOR CHROME EFFECT', 'COLOR CHROME FX BLUE']   # M47: halation SIZE


def test_choices_follow_the_requested_controls():
    rows = {(row[0], row[1]): row[2] for row in fx_menu.ROWS}
    rows = {label: choices for (key, label), choices in rows.items() if key != 6} | {'HALATION SIZE': rows[(6, 'SIZE')]}
    assert rows['ROUGHNESS'] == ('OFF', 'WEAK', 'STRONG') and rows['SIZE'] == ('SMALL', 'LARGE')
    assert rows['STRENGTH'] == ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA') and rows['COLOR'] == ('WARM', 'RED', 'NEUTRAL')   # M47: ULTRA
    assert rows['HALATION SIZE'] == ('REALISTIC', 'MEDIUM', 'LARGE')
    assert rows['COLOR CHROME EFFECT'] == rows['COLOR CHROME FX BLUE'] == ('OFF', 'WEAK', 'STRONG')


def test_no_noise_reduction_or_tone_row_is_exposed():
    assert not any('NOISE' in row[1] or 'TONE' in row[1] for row in fx_menu.ROWS)


def test_hooks_check_stock_words():
    image = stock_image.load('x100t-111')
    for site, word in still_effects.SETTING_WORDS.items():
        assert image.u32(site) == word
    assert image.u32(still_effects.COMMIT_SITE) >> 24 == 0xeb


def test_clean_card_starts_off():
    store = run('off-menu')['store']
    assert store['load_status'] == 6 and store['values'] == [0] * 6 and store['saves'] == 0


def test_selection_is_saved():
    store = run('grain-menu')['store']
    assert store['values'][:2] == [1, 1] and store['save_status'] == 0 and store['saves'] == 2


def test_back_does_not_change_or_save():
    store = run('back')['store']
    assert store['values'] == [0] * 6 and store['saves'] == 0


def test_settings_survive_shutdown_and_cold_boot():
    first, second = run('persist-a'), run('persist-b')
    assert first['halt']['kind'] in ('supply-off', 'stock-halt')
    assert second['store']['load_status'] == 0 and second['store']['values'] == first['store']['values'] == [2, 0, 0, 1, 0, 0]
    assert second['store']['saves'] == 0 and second['state']['strength'] == 3 and second['state']['runs'] == 1


def test_cold_boot_shot_has_the_effect_without_menu_use(compare):
    assert compare['cold_boot_second_file_size'] == run('persist-a')['photos'][0]['bytes']


def test_damaged_record_is_refused():
    report = run('corrupt')
    assert report['store']['load_status'] == 0xffffffff and report['store']['values'] == [0] * 6 and report['photos'][-1]['bytes'] == 1268221


@pytest.mark.parametrize('name,gain_bytes', [('h10', 1292189), ('h20', 1330347), ('h30', 1369304), ('h11', 1327098), ('h21', 1383999), ('h31', 1441691), ('h32', 1258176)])
def test_halation_grid_matches_engine_sizes(name, gain_bytes):
    assert run(name)['photos'][0]['bytes'] == gain_bytes


@pytest.mark.parametrize('strength', [1, 2, 3])
@pytest.mark.parametrize('color,engine', [(0, 0), (1, 2), (2, 1)])
def test_halation_grid_reaches_the_engine(strength, color, engine):
    state = run(f'h{strength}{color}')['state']
    assert state['halo'] == strength and state['halo_color'] == engine and state['halo_lit'] > 0
    assert state['lease_acquires'] == state['lease_releases'] == 1


def test_black_and_white_default_stays_black_and_white(compare):
    assert compare['acros-warm'] == [128, 128, 1] and compare['acros-neutral'] == [128, 128, 1]


def test_red_override_on_acros_is_intentional(compare):
    low, high, color = compare['acros-red']
    assert color == 2 and low < 128 < high


def test_color_chrome_controls_are_independent(compare):
    assert compare['chrome_changes_image'] > 0 and compare['blue_changes_image'] > 0 and compare['chrome_differs_from_blue'] > 0
    assert run('chrome-only')['store']['values'] == [0, 0, 0, 0, 2, 0] and run('blue-only')['store']['values'] == [0, 0, 0, 0, 0, 2]
    assert run('chrome-only')['photos'][0]['bytes'] == 1343480 and run('blue-only')['photos'][0]['bytes'] == 1424258


def test_repeated_shots_from_native_settings():
    report = run('seq')
    assert report['state']['runs'] == 3 and [p['bytes'] for p in report['photos']] == [5260361, 5258661, 5258798]


def test_bracket_from_native_settings():
    assert run('bracket')['state']['runs'] == 3 and len(run('bracket')['photos']) == 3


def test_raw_jpeg_from_native_settings():
    state = run('rawjpeg')['state']
    assert state['runs'] == 1 and state['repeats'] == 1


def test_film_picker_works_with_rows():
    assert run('eterna-red')['film']['fsim'] == 14 and run('acros-red')['film']['fsim'] == 20


def test_custom_row_still_works():
    assert run('c1')['failure'] is None and len(run('c1')['photos']) == 1


def test_nothing_writes_stock_settings():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert 'EFFECTS.BIN' in source and 'nand' not in source.lower().replace('stock settings or nand', '')


def test_record_is_a_plain_reusable_struct():
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    assert 'struct fx_settings_file' in header and 'struct fx_set' in header and 'FX_SET_COUNT 8' in header


def test_tone_words_depend_on_film():
    row = load(DEV / 'reports/tone/films.json')
    assert row['films']['14'] == row['base'] and row['films']['1'] != row['base'] and row['films']['1'] == row['films']['3']


@pytest.mark.parametrize('name,sha', [('strong', '3ed67a8b'), ('fxb', '3265c53e'), ('off', 'cfebf07f')])
def test_final_build_keeps_direct_images(name, sha):
    assert load(DEV / f'reports/final2/{name}/run.json')['photos'][0]['sha256'].startswith(sha)


def test_final_build_keeps_raw_jpeg():
    report = load(DEV / 'reports/final2/rawjpeg/run.json')
    assert report['photos'][0]['sha256'] == load(DEV / 'reports/final/rawjpeg/run.json')['photos'][0]['sha256']
