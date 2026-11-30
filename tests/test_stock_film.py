# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock film parameters. Inputs: hash-checked firmware and a recorded boot's cfgdata."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from x100t_dev import film_recipes, film_tables, stock_film_model as model
from x100t_dev.stock_image import ROOT

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
CFG = REPORTS / 'cfg-defaults-x100t-300M.bin'
X70_CFG = ROOT / 'research/hardware/ff80-af-readonly-20261004T233132Z-831e0b43/cfgdata.bin'
IDENTITY = (film_recipes.Span(0x1445dec, 0x1449000, 0), film_recipes.Span(0xb624e0, 0xb624e8 + 42 * 0x48, 0))


@pytest.fixture(scope='session')
def extracted(x100t):
    if not CFG.exists():
        pytest.skip('Run the cfgdata probe first')
    return model.extract(x100t, CFG)


def test_table_locator_control_returns_x70_addresses_on_x70(x70):
    located = film_tables.locate(x70, x70)
    evidenced = [row for row in located.values() if row.target is not None]
    assert len(evidenced) == 14 and all(row.target == row.source for row in evidenced)


def test_x100t_tables_are_located_independently_with_one_offset(x70, x100t):
    located = film_tables.locate(x70, x100t)
    offsets = {row.target - row.source for row in located.values() if row.target is not None}
    assert offsets == {-0x11590}
    assert sum(row.target is not None for row in located.values()) == 14


def test_translation_refuses_outside_located_spans(x100t):
    firmware = film_recipes.TranslatedFirmware(x100t, film_recipes.X100T_SPANS)
    with pytest.raises(KeyError):
        firmware.u16(0x1000000)


def test_extractor_control_reproduces_the_checked_in_x70_recipes(x70):
    result = film_recipes.recipes(x70, X70_CFG, spans=IDENTITY)
    reference = json.loads((ROOT / 'research/film-simulation/recipes-srgb.json').read_text())
    for film, recorded in zip(result['film_sims'], reference['film_sims'], strict=True):
        for key, value in recorded.items():
            if key in film:
                assert json.dumps(film[key], sort_keys=True) == json.dumps(value, sort_keys=True), (film['fsim'], key)


def test_film_index_table_is_stock_on_x100t(x100t):
    table = 0x10a3cd8
    values = [x100t.u32(x100t.u32(table + 4 * i)) & 0xff for i in range(13)]
    assert values == [5, 0, 4, 2, 3, 1, 2, 2, 2, 2, 6, 7, 8]


def test_velvia_is_film_index_four_with_its_matrix(extracted):
    velvia = model.select(extracted, 'VELVIA')
    assert (velvia['film_index'], velvia['color_matrix']['selector']) == (4, 2)
    assert velvia['color_matrix']['q10'][:3] == [1267, -313, 70]


@pytest.mark.parametrize('name,fsim', sorted(model.FILMS.items()))
def test_x100t_recipe_reproduces_every_recorded_film_word(extracted, name, fsim):
    words = model.film_words(model.select(extracted, name), extracted['curves'], model.RECORDED_X70_CHROMA_SCALE)
    recorded = model.observed_words()[fsim]
    different = {hex(offset): (hex(value), hex(recorded[offset]))
                 for offset, value in words.items() if recorded.get(offset) != value}
    assert not different


def test_selecting_velvia_changes_only_film_groups(extracted):
    changes = model.changed_words(extracted, 'PROVIA', 'VELVIA')
    assert changes and all(0x400 <= offset < 0x658 for offset in changes)
    assert {0x400, 0x604, 0x640}.intersection(changes)


def test_velvia_renders_more_saturated_than_provia(extracted):
    table = {offset: value for offset, value in model.observed_words()[0].items()
             if offset in model.GAIN_TABLE_WORDS}
    patch = np.array([[[900.0, 300.0, 200.0], [250.0, 700.0, 300.0], [200.0, 300.0, 900.0]]])
    results = {}
    for name in ('PROVIA', 'VELVIA'):
        _, cb, cr = model.render_patch(extracted, name, table, patch)
        results[name] = float(np.mean(np.hypot(cb, cr)))
    assert results['VELVIA'] > results['PROVIA']


def test_recipe_output_is_deterministic(extracted, x100t):
    again = model.extract(x100t, CFG)
    digest = lambda value: hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()
    assert digest(extracted['film_sims']) == digest(again['film_sims'])
