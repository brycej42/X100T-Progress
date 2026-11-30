# SPDX-License-Identifier: GPL-2.0-or-later
"""Native film selection and Phase 1 findings, from recorded runs on the final build.

Selection in menu2 and paths2 is physical key input only: the adapter's trigger stays unset.
Nothing here is camera evidence or a color result.
"""
import json
from pathlib import Path
import struct

import numpy as np
import pytest
from PIL import Image

from x100t_dev import film_processing_compare as compare
from x100t_dev import film_menu, hook_verify, neutral_analysis, stock_image

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports/film-processing'
MENU, PATHS, FINAL, TRACE = BASE / 'menu2', BASE / 'paths2', BASE / 'final2', BASE / 'trace'
CAPTURE_ALL = hook_verify.ROOT / '.tools/x100t-dev/reports/film-capture-all'
SWEEP = hook_verify.ROOT / '.tools/x100t-dev/reports/rec-sweep-1/rec-sweep.json'
FILMS = range(14, 20)
NO_TRIGGER = 0xffffffff


def run(film):
    return json.loads((MENU / f'film-{film}/run.json').read_text())


def pixels(path):
    return np.asarray(Image.open(path).convert('RGB'))


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def words(image, address, count):
    return list(struct.unpack(f'<{count}I', image.read(address, count * 4)))


@pytest.mark.parametrize('film', FILMS)
def test_native_selection_reaches_the_film_value_without_substitution(film):
    row = run(film)
    assert row['failure'] is None
    assert (row['after']['ui'], row['after']['system'], row['after']['fsim']) == (3, 1, film)
    assert row['adapter']['trigger'] == NO_TRIGGER


@pytest.mark.parametrize('film', FILMS)
def test_native_selection_words_equal_prediction_and_upload(film):
    result = compare.compare_run(run(film), compare.profiles()[film])
    assert result['model_mismatches'] == {} and result['unexpected'] == {}
    assert result['uploaded_words'] > 0 and result['uploaded_mismatches'] == 0


@pytest.mark.parametrize('film', FILMS)
def test_native_photo_matches_the_isolated_adapter_pixels(film):
    native = run(film)
    isolated = json.loads((FINAL / f'film-{film}/run.json').read_text())
    assert np.array_equal(pixels(MENU / f'film-{film}' / native['selected_photo']['file']),
                          pixels(FINAL / f'film-{film}' / isolated['selected_photo']['file']))
    assert native['reopened']['fsim'] == film


def test_stock_films_unchanged_with_the_menu_installed():
    recorded = json.loads((MENU / 'regression/regression.json').read_text())
    captures = json.loads((CAPTURE_ALL / 'film-capture.json').read_text())['rows']
    sweep = json.loads(SWEEP.read_text())['rows']
    assert len(recorded['rows']) == 11
    assert sum(recorded['adapter']['recipe_hits'].values()) == 0
    for row, capture, swept in zip(recorded['rows'], captures, sweep):
        assert row['words'] == swept['words'] and row['uploaded'] == swept['uploaded']
        assert np.array_equal(pixels(MENU / 'regression' / row['file']), pixels(CAPTURE_ALL / capture['file']))


def test_custom_slot_save_and_recall_returns_eterna():
    report = json.loads((PATHS / 'custom/keys.json').read_text())
    assert [row['fsim'] for row in report['rows']][-1] == 14
    assert report['adapter']['trigger'] == NO_TRIGGER and report['adapter']['recipe_hits']['chroma_still'] == 1
    eterna = json.loads((FINAL / 'film-14/run.json').read_text())['selected_photo']['patches']
    assert report['photos'][-1]['patches'] == eterna


def test_bracket_slot_stores_the_added_film():
    report = json.loads((PATHS / 'bracket/keys.json').read_text())
    assert report['rows'][-1]['brackets'] == [0, 14, 1]


def test_stock_restart_control_loses_a_stock_film_too():
    control = json.loads((BASE / 'paths/persist-stock/persist.json').read_text())
    assert control['selected']['fsim'] == 3 and control['stock-restart']['after_boot']['fsim'] == 0


def test_film_bracket_does_not_capture_without_any_adapter():
    report = json.loads((BASE / 'paths/bkt-stock/keys.json').read_text())
    assert report['adapter'] is None and report['photos'] == []


def test_located_nodes_are_44_bytes_with_film_setting(image):
    for node in film_menu.FILM_NODES:
        assert words(image, node, 11)[2] == film_menu.FILM_SETTING
    for node, (_, setting, _) in film_menu.BRACKET_NODES.items():
        assert words(image, node, 11)[2] == setting


def test_availability_tables_list_every_film_in_nine_word_rows(image):
    for entry in film_menu.AVAILABILITY_ENTRIES:
        table = image.u32(entry)
        column = [image.u32(table + index * 36) for index in range(13)]
        assert column[-1] == film_menu.END and 13 in column


def test_film_builder_writes_literal_zero_film_on_x100t(image):
    assert image.u32(0x11f57fc) == 0xe3a03000
    assert image.u32(0x11f5800) == 0xe50b3040 and image.u32(0x11f5804) == 0xe50b303c
    assert image.u32(0x11f587c) == 0x15ef1ac


def test_temporary_contexts_are_on_the_stack_and_film_zero():
    trace = json.loads((TRACE / 'neutral2/trace.json').read_text())
    gain_b = [row for row in trace if row['hook'] == 'gain_b']
    assert gain_b and {row['dev'] for row in gain_b} == {'0xd9bf64'}
    assert all(row['w114'] == '0x0' for row in gain_b)
    capture = [row for row in trace if row['dev'] == '0x1575c7c']
    assert {row['hook'] for row in capture} >= {'gain_a', 'chroma_still', 'tone_parts', 'bands_serialize'}
    assert all(row['w114'] == '0x13' for row in capture if row['hook'] == 'gain_a')


def test_film_zero_context_reaches_the_live_bank_only_transiently():
    run_data = json.loads((TRACE / 'neutral3/run.json').read_text())
    chroma = [row['value'] for row in run_data['bank_writes'] if row['address'] == '0xfff19604']
    assert '0x1ffa050f' in chroma and chroma[-1] == '0x400'


def test_still_bank_differs_from_provia_only_by_the_38_film_words():
    neutral = json.loads((TRACE / 'neutral2/run.json').read_text())['still_writes']
    provia = json.loads((TRACE / 'control2/run.json').read_text())['still_writes']
    first = {row['address']: row['value'] for row in neutral}
    second = {row['address']: row['value'] for row in provia}
    assert sum(first[key] != second[key] for key in first) == 38


def test_neutral_jpeg_is_predicted_from_provia_by_the_words_alone():
    result = neutral_analysis.analyze()
    assert len(result['well_fitted']) == 12
    assert result['mean_abs_error'] < 1.0
    assert result['neutral_mean'] < result['provia_mean'] / 3
    assert result['neutral_curve']['512'] < result['provia_curve']['512'] / 2


def test_only_chroma_differs_between_x70_and_x100t_provia_words():
    from x100t_dev.stock_film_model import observed_words
    x70 = observed_words()[0]
    row = json.loads((FINAL / 'film-19/run.json').read_text())
    x100t = compare.words(row['provia_words'])
    shared = [offset for offset in x70 if 0x400 <= offset < 0x660 and offset in x100t]
    assert len(shared) == 30
    assert [offset for offset in shared if x70[offset] != x100t[offset]] == [0x604, 0x608]


def test_playback_refusal_is_shared_with_stock():
    for name in ('playback', 'playback-stock'):
        text = (PATHS / f'{name}.log').read_text()
        assert 'unmodeled MMIO write4 at 0xfff85050' in text
