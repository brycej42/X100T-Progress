# SPDX-License-Identifier: GPL-2.0-or-later
"""X100VI recipes on X100T's word layout: conversion checks, not color claims."""
import hashlib
import json
from pathlib import Path

import pytest

from x100t_dev import stock_film_model as model, x100vi_films as films
from x100t_dev.stock_image import ROOT

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
SHEET = REPORTS / 'x100vi-sheet'
SOURCE = ROOT / 'firmware/x100vi/1.31/original/FPUPDATE.DAT'


@pytest.fixture(scope='module')
def recipes():
    return json.loads((SHEET / 'x100t-recipes.json').read_text())


def test_source_is_the_registered_update():
    registered = json.loads((ROOT / 'firmware/x100vi/1.31/firmware.json').read_text())['source']['sha256']
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == registered


def test_extractor_recovered_every_film_entry():
    engine = json.loads(films.ENGINE.read_text())
    assert (len(engine['films']), len(engine['curves'])) == (23, 34)


def test_all_four_target_films_are_present(recipes):
    assert set(recipes) == set(films.TARGETS)


def test_every_recipe_fits_the_engine_ranges(recipes):
    for recipe in recipes.values():
        assert len(recipe['matrix']) == 9 and len(recipe['chroma']) == 4 and len(recipe['points']) == 28
        assert sum(2 ** value for value in recipe['segments']) == 256
        assert all(-4096 <= value <= 4095 for value in recipe['matrix'] + recipe['chroma'])
        assert all(0 <= value <= 16383 for value in recipe['points'])


def test_recipes_write_only_the_stock_film_words(recipes, x100t):
    extracted = model.extract(x100t, REPORTS / 'cfg-defaults-x100t-300M.bin')
    stock = model.film_words(model.select(extracted, 'PROVIA'), extracted['curves'])
    assert all(set(films.words(recipe)) == set(stock) for recipe in recipes.values())


def test_chroma_order_matches_executed_x100t_shape(x100t):
    """Builder order has the two large terms first and last, as stock X100T does."""
    engine = json.loads(films.ENGINE.read_text())
    source = engine['films'][0]['chroma_matrix']['coefficients']['q10_builder_order']
    extracted = model.extract(x100t, REPORTS / 'cfg-defaults-x100t-300M.bin')
    stock = extracted['film_sims'][0]['chroma_matrix']['q10']
    for values in (source, stock):
        assert abs(values[0]) > 4 * abs(values[1]) and abs(values[3]) > 4 * abs(values[2])


def test_relative_matrix_of_provia_is_exactly_x100t_provia(x100t):
    extracted = model.extract(x100t, REPORTS / 'cfg-defaults-x100t-300M.bin')
    target = extracted['film_sims'][0]['color_matrix']['q10']
    assert films.relative_matrix(films.provia_source(), films.provia_source(), target) == target


def test_films_differ_from_each_other_and_from_provia():
    metrics = json.loads((SHEET / 'metrics.json').read_text())
    values = [metrics[f'{name} direct']['chroma'] for name in films.TARGETS] + [metrics['PROVIA stock']['chroma']]
    assert len(set(values)) == len(values)


def test_bleach_bypass_is_the_least_saturated():
    metrics = json.loads((SHEET / 'metrics.json').read_text())
    bleach = metrics['Bleach Bypass direct']['chroma']
    assert all(bleach < metrics[f'{name} direct']['chroma'] for name in films.TARGETS if name != 'Bleach Bypass')
