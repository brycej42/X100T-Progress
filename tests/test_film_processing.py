# SPDX-License-Identifier: GPL-2.0-or-later
"""Recorded firmware-execution results of the film processing adapter, on one final build.

Runs come from film_processing_run.py on a strict REC board. Selection is test code.
Nothing here measures X100T color accuracy.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from x100t_dev import film_processing_compare as compare
from x100t_dev import hook_verify
from x100t_dev.film_processing_mod import BUILD, sites

FINAL = hook_verify.ROOT / '.tools/x100t-dev/reports/film-processing/final2'
CAPTURE_ALL = hook_verify.ROOT / '.tools/x100t-dev/reports/film-capture-all'
SWEEP = hook_verify.ROOT / '.tools/x100t-dev/reports/rec-sweep-1/rec-sweep.json'
FILMS = (14, 15, 16, 17, 18, 19)
RECIPE_SITES = ('translate', 'translate_filter', 'matrix', 'chroma_still', 'chroma_live', 'gain_a', 'bands_serialize',
                'bands_paired', 'tone_forward', 'tone_parts', 'metadata')


def run(name):
    return json.loads((FINAL / name / 'run.json').read_text())


def pixels(path):
    return np.asarray(Image.open(path).convert('RGB'))


@pytest.fixture(scope='module')
def verification():
    return json.loads(hook_verify.OUTPUT.read_text())


def test_every_hook_routine_matches_x70_word_for_word(verification):
    assert len(verification) == 12
    for row in verification:
        count, other, same = row['words']
        assert count == other == same, row['hook']


def test_every_hook_callee_matches_x70_and_the_located_address(verification):
    for row in verification:
        count, other, same = row['callee_words']
        assert count == other == same, row['hook']
        assert row['x100t_at_offset'] == row['x100t_callee_located']
        assert row['x70_callee'] == row['x70_callee_located']


def test_all_recorded_runs_used_one_build():
    """These runs predate the ten-film adapter; their pinned six-film build is the reference."""
    digest = (FINAL / 'build.sha256').read_text().split()[0]
    for name in ('identity', 'control', *[f'film-{film}' for film in FILMS]):
        assert run(name)['region_sha256'] == digest


@pytest.mark.parametrize('name', ['stock', 'identity', 'control', *[f'film-{film}' for film in FILMS]])
def test_run_finished_in_real_rec(name):
    row = run(name)
    assert row['failure'] is None
    assert (row['after']['ui'], row['after']['system'], row['after']['fsim']) == (3, 1, 3)
    if name != 'stock':
        assert row['region_code_intact'] is True
        assert row['after_photo']['unknown_site'] == '0x0'


@pytest.mark.parametrize('film', FILMS)
def test_film_words_equal_the_recipe_prediction_and_upload(film):
    result = compare.compare_run(run(f'film-{film}'), compare.profiles()[film])
    assert result['model_mismatches'] == {}
    assert result['unexpected'] == {}
    assert result['uploaded_mismatches'] == 0 and result['uploaded_words'] > 0


@pytest.mark.parametrize('film', FILMS)
def test_recipe_reaches_every_exercised_hook_in_a_capture(film):
    hits = run(f'film-{film}')['after_photo']['recipe_hits']
    assert all(hits[name] > 0 for name in RECIPE_SITES)


def test_second_gain_hook_runs_outside_any_recipe_context():
    state = run('film-19')['after_photo']
    assert state['calls']['gain_b'] > 0 and state['recipe_hits']['gain_b'] == 0
    assert state['gain_context']['b'][4] == '0x0'


def test_adapter_with_nothing_selected_equals_stock():
    stock, identity = run('stock'), run('identity')
    assert identity['selected_words'] == stock['selected_words']
    assert identity['uploaded'] == stock['uploaded']
    assert sum(identity['after_photo']['recipe_hits'].values()) == 0
    assert np.array_equal(pixels(FINAL / 'identity' / identity['selected_photo']['file']),
                          pixels(FINAL / 'stock' / stock['selected_photo']['file']))


def test_control_returns_to_provia_words_and_pixels():
    control = run('control')
    assert control['selected_words'] == control['provia_words']
    assert np.array_equal(pixels(FINAL / 'control' / control['selected_photo']['file']),
                          pixels(FINAL / 'control' / control['provia_photo']['file']))


def test_all_eleven_stock_films_are_unchanged_by_the_adapter():
    recorded = json.loads((FINAL / 'regression/regression.json').read_text())
    captures = json.loads((CAPTURE_ALL / 'film-capture.json').read_text())['rows']
    sweep = json.loads(SWEEP.read_text())['rows']
    rows = recorded['rows']
    assert len(rows) == len(captures) == len(sweep) == 11
    assert recorded['adapter']['unknown_site'] == '0x0'
    assert sum(recorded['adapter']['recipe_hits'].values()) == 0
    for row, capture, swept in zip(rows, captures, sweep):
        assert row['fsim'] == capture['fsim']
        assert row['words'] == swept['words']
        assert row['uploaded'] == swept['uploaded']
        assert np.array_equal(pixels(FINAL / 'regression' / row['file']), pixels(CAPTURE_ALL / capture['file']))


def test_model_responds_to_the_uploaded_words_on_identical_input():
    row = run('film-14')
    provia = compare.render(compare.words(row['provia_words']))
    eterna = compare.render(compare.words(row['selected_words']))
    assert provia['y'] != eterna['y']
    gray = 6
    assert provia['chroma'][gray] == eterna['chroma'][gray] == 0
    colored = [index for index in range(12) if index != gray]
    assert all(eterna['chroma'][index] < provia['chroma'][index] for index in colored)


def test_model_render_from_firmware_words_equals_render_from_recipe():
    row = run('film-14')
    words = compare.words(row['selected_words'])
    rebuilt = dict(compare.words(row['provia_words']))
    rebuilt.update(compare.predicted(compare.profiles()[14]))
    assert compare.render(words) == compare.render(rebuilt)


def test_film_tag_is_private_and_jpegs_differ():
    hashes = {run(f'film-{film}')['selected_photo']['sha256'] for film in FILMS}
    assert len(hashes) == len(FILMS)


def test_hook_sites_are_twelve_distinct_words():
    addresses = [site for _, site, _ in sites()]
    assert len(set(addresses)) == 12
