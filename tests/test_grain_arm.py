# SPDX-License-Identifier: GPL-2.0-or-later
"""Grain as emulated ARM: recorded runs against the oracle, stock, and the output limits."""
import json

import numpy as np
import pytest

from x100t_dev import grain_reference, hook_verify

G = hook_verify.ROOT / '.tools/x100t-dev/reports/grain-arm'
SETTINGS = ('weak-small', 'weak-large', 'strong-small', 'strong-large')


def run(name):
    return json.loads((G / name / 'run.json').read_text())


def sha(name, index=0):
    return run(name)['photos'][index]['sha256']


@pytest.mark.parametrize('strength,size', [(1, 1), (3, 1), (1, 2), (3, 2)])
def test_numpy_port_equals_taylors_oracle(strength, size):
    rows = np.random.default_rng(3).integers(0, 256, (36, 136), dtype=np.uint8)
    oracle = grain_reference.oracle()
    expected = oracle.apply(rows, 64, strength, size, seed=99, tile=oracle.template_bins(size))
    assert np.array_equal(expected, grain_reference.apply(rows, 64, strength, size, 99))


@pytest.mark.parametrize('name', SETTINGS)
def test_arm_plane_equals_the_oracle_and_leaves_chroma(name):
    row = json.loads((G / 'plane-compare.json').read_text())[name]
    assert row['differs_from_oracle'] == 0 and row['chroma_changed'] == 0 and row['padding_changed'] == 0 and row['changed_bytes'] > 8_000_000


@pytest.mark.parametrize('name', SETTINGS)
def test_arm_jpeg_equals_the_host_jpeg(name):
    assert sha(name) == json.loads((G / f'host-{name}/run.json').read_text())['sha256']


def test_grain_off_is_byte_identical_to_stock():
    assert sha('off') == sha('control')


def test_bracket_off_is_byte_identical_to_stock():
    assert [p['sha256'] for p in run('bracket-off')['photos']] == [p['sha256'] for p in run('bracket-control')['photos']]


def test_raw_jpeg_off_is_byte_identical_to_stock():
    assert sha('rj2-off') == sha('rj2-control')


@pytest.mark.parametrize('name', ['film-cneg', 'film-acros'])
def test_film_off_is_byte_identical(name):
    assert sha(f'{name}-off') == sha(f'{name}-control')


@pytest.mark.parametrize('film', [1, 11, 18, 22])
def test_film_sweep(film):
    base = G / 'films'
    load = lambda key: json.loads((base / f'{key}{film}/run.json').read_text())
    control, off, grained = load('c'), load('o'), load('g')
    assert control['film']['fsim'] == film and control['failure'] is None
    assert control['photos'][0]['sha256'] == off['photos'][0]['sha256']
    assert grained['failure'] is None and grained['state']['runs'] == 1 and grained['photos'][0]['bytes'] > control['photos'][0]['bytes']


def test_fx_blue_is_preserved_by_the_combined_build():
    assert sha('fxb-only').startswith('3265c53e')


def test_consecutive_shots_run_once_each_with_fresh_seeds():
    report = run('seq3')
    assert report['state']['runs'] == 3 and len(report['photos']) == 3 and report['state']['armed'] == 0
    assert len({photo['sha256'] for photo in report['photos']}) == 3
    assert report['state']['last_seed'] == report['state']['seed'] + 2 * 40503


def test_bracket_runs_once_per_frame():
    report = run('bracket2')
    assert report['state']['runs'] == 3 and len(report['photos']) == 3 and report['failure'] is None


def test_raw_jpeg_runs_once_and_marks_the_repeat():
    state = run('rj2-strong')['state']
    assert state['runs'] == 1 and state['repeats'] == 1
    assert [row['encoded'] for row in state['log']] == [1920, 4896] and [row['repeat'] for row in state['log']] == [0, 1]


def test_raw_only_does_not_make_the_next_jpeg_a_repeat():
    report = run('rawonly-then-jpeg')
    assert report['state']['runs'] == 2 and report['state']['repeats'] == 0


def test_raf_raw_data_is_untouched():
    row = json.loads((G / 'raf-compare.json').read_text())
    assert row['raw_equal'] and row['raw_bytes'] == 32_909_312 and not row['preview_equal']


def test_color_then_grain_composes_exactly():
    row = json.loads((G / 'combo-compare.json').read_text())
    assert row['color_then_grain_differs_from_oracle'] == 0 and row['orders_differ_bytes'] > 0
    assert row['order0_luma_delta_sd_saturated'] < row['order1_luma_delta_sd_saturated'] and all(row['chroma_same_as_control'])


@pytest.mark.parametrize('name,attempts', [('t12', 3), ('t12s', 4), ('t12r', 3), ('t40', 6), ('t100', 8)])
def test_stock_retries_until_the_file_fits(name, attempts):
    report = run(name)
    encode = report['shots'][0]['encode']
    assert encode['index'] == attempts and encode['error'] == 0 and report['photos'][0]['bytes'] < 11_985_408
    assert report['state']['runs'] == (1 if name != 't12' else 1)


def test_bound_raise_is_clamped_below_capacity():
    state = run('t12r')['state']
    assert state['raised_from'] == 10_786_867 and state['raised_to'] == 11_745_700 and state['raised_to'] < 11_985_408


def test_encoder_starts_on_the_plane_only_after_the_pass():
    report = run('watch')['during_pass']
    start = report['window'][0]
    plane = [row for row in report['source_writes'] if row[1] == '0x46a0e7c0']
    assert plane and plane[0][2] > start + 3_000_000


def test_cache_model_is_absent_and_recorded():
    assert run('strong-small')['state']['geometry'] == 0
    text = (hook_verify.ROOT / '.tools/x100t-dev/X100T_GRAIN_ARM.md').read_text(encoding='utf8')
    assert 'Caches are not verified' in text and 'NO SAFE REGION VERIFIED' in text


def test_no_grain_menu_is_exposed():
    from x100t_dev import film_assets
    assert not any('GRAIN' in film.label.upper() for film in film_assets.load())
