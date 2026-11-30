# SPDX-License-Identifier: GPL-2.0-or-later
"""ACROS prototypes and offline boot facts, from recorded runs and firmware bytes."""
import json

import numpy as np
import pytest

from x100t_dev import acros_recipes, film_processing_mod as mod, hook_verify, stock_image

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
FINAL = BASE / 'film-final'
LOADER = json.loads((BASE / 'boot/loader-audit.json').read_text())


@pytest.fixture(scope='module')
def recipes():
    return acros_recipes.recipes()


@pytest.fixture(scope='module')
def mono():
    return json.loads((FINAL / 'mono-jp/run.json').read_text())


def luma(mono):
    return {film: np.array(photo['patches'])[:, 0] for film, photo in zip(mono['fsims'], mono['photos'])}


def test_recipes_use_new_ids_and_zero_chroma(recipes):
    assert [row['enum'] for row in recipes] == [20, 21, 22, 23]
    assert all(row['chroma'] == [0, 0, 0, 0] for row in recipes)


def test_recipes_use_x100t_stock_filter_matrices(recipes):
    stock = acros_recipes.stock_matrices()
    assert [row['matrix'] for row in recipes] == [stock[7], stock[9], stock[8], stock[10]]


def test_all_variants_share_one_mapped_tone(recipes):
    assert len({tuple(row['points']) for row in recipes}) == 1
    assert recipes[0]['points'] != acros_recipes.direct_tone()['points']


def test_mapped_tone_does_not_lift_the_toe(recipes):
    assert recipes[0]['points'][1] < 200 < acros_recipes.direct_tone()['points'][1]


def test_adapter_holds_ten_films():
    manifest = json.loads((mod.BUILD / 'manifest.json').read_text())
    assert [row['enum'] for row in manifest['profiles']] == list(range(14, 24))


def test_native_selection_order(mono):
    assert mono['failure'] is None and mono['fsims'] == [20, 21, 22, 23, 7, 9, 8, 10]


def test_every_frame_is_neutral(mono):
    assert all(np.ptp(np.array(photo['patches']), axis=1).max() == 0 for photo in mono['photos'])


def test_private_film_mode(mono):
    assert [photo['film_mode'].get('value') for photo in mono['photos'][:4]] == ['0xf106', '0xf107', '0xf108', '0xf109']
    assert all(photo['film_mode'].get('absent') for photo in mono['photos'][4:])


@pytest.mark.parametrize('acros,stock', [(20, 7), (21, 9), (22, 8), (23, 10)])
def test_acros_differs_from_its_stock_control(mono, acros, stock):
    values = luma(mono)
    assert np.abs(values[acros] - values[stock]).max() > 1


def test_filters_separate_colors(mono):
    values = luma(mono)
    assert np.abs(values[22] - values[23]).max() > 10


def test_stock_playback_opens_every_frame(mono):
    assert [row['ui'] for row in mono['screens']] == [4] * 8


def test_english_crash_is_recorded_without_the_adapter():
    assert not (FINAL / 'mono-en-stock/run.json').exists()


def test_x100t_loader_is_not_x70s():
    assert LOADER['x100t']['loader_sha256'] != LOADER['x70']['loader_sha256']
    assert LOADER['loader_identical_bytes'] < 262144


def test_resident_unit_is_larger_than_x70s():
    assert LOADER['x100t']['units'][2]['declared_size'] == 0x393a98
    assert LOADER['x70']['units'][2]['declared_size'] == 0x2423e4


def test_mpu_table_has_the_uncached_alias():
    rows = json.loads((BASE / 'boot/mpu-regions.json').read_text())
    assert rows[0]['base'] == '0x0' and rows[0]['access'] == '0x303'
    assert rows[1]['base'] == '0x40000000' and rows[1]['access'] == '0x30c'


def test_runtime_mpu_writer_exists():
    image = stock_image.load('x100t-111')
    assert image.u32(0x8a0700) == 0xee060f12 and image.u32(0x8a0704) == 0xe3a00003


def test_census_does_not_claim_safety():
    census = json.loads((BASE / 'boot/census1/census.json').read_text())
    assert 'Not proof of safety' in census['limits']
    assert ['0x4c4000', '0x600000', 1264] in census['zero_and_unchanged_outside_loaded']


def test_memory_document_keeps_the_verdict():
    assert 'NO SAFE REGION VERIFIED' in (hook_verify.ROOT / '.tools/x100t-dev/X100T_MEMORY_SAFETY.md').read_text(encoding='utf8')


def test_bracket_with_acros_saves_three_films():
    report = json.loads((FINAL / 'bracket-acros/run.json').read_text())
    assert report['failure'] is None and report['brackets'] == [0, 20, 1] == report['brackets_after']
    assert [frame['film_mode'][2] for frame in report['frames']] == ['0000', '06f1', '2001']
    assert report['frames'][1]['patches'][0] == [19.0, 19.0, 19.0]
    assert report['after_bracket']['fsim'] == 0 and len(report['single_after']) == 1


def test_acros_survives_shutdown_and_cold_boot():
    assert json.loads((FINAL / 'shutdown-20/shutdown.json').read_text())['final']['fsim'] == 20
    report = json.loads((FINAL / 'boot-20/start.json').read_text())
    assert report['failure'] is None and report['after_boot']['fsim'] == 20
    assert report['photos'][0]['patches'][0] == [19.0, 19.0, 19.0]
