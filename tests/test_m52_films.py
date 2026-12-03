# SPDX-License-Identifier: GPL-2.0-or-later
"""M52 host tier: the X100VI -> X100T relative transfer (src/x100t_dev/film_transfer.py), the adapter rows it changes, and
the recorded film evidence in reports/m52-prov (X100T_M52_FILM_SIMULATION_ACCURACY.md, X100T_M52_CALIBRATION.md).
No emulator run, no camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import film_processing_mod as mod, film_transfer  # noqa: E402

P = DEV / 'reports/m52-prov'
EVIDENCE = json.loads((P / 'm52.json').read_text())
METHOD = json.loads((P / 'transfer-method.json').read_text())
INVENTORY = json.loads((P / 'film-inventory.json').read_text())
CHANGED = {14, 16, 17, 18}


@pytest.fixture(scope='module')
def context():
    return film_transfer._context()


@pytest.fixture(scope='module')
def profiles():
    return {p['enum']: p for p in mod.recipes_source()[1]}, {p['enum']: p for p in mod.recipes_source(relative=False)[1]}


# ---------------- the transfer ----------------
def test_provia_transfers_to_x100t_provia_exactly(context):
    engine, stock, provia_t = context
    moved = film_transfer.transfer(0, engine, stock, provia_t)
    assert moved['matrix'] == stock['film_sims'][0]['color_matrix']['q10']
    assert moved['chroma'] == stock['film_sims'][0]['chroma_matrix']['q10']
    assert max(abs(a - b) for a, b in zip(moved['points'], provia_t['points'])) <= 2


def test_only_the_four_x100vi_films_change(profiles):
    new, old = profiles
    assert set(new) == set(old)
    for enum in new:
        same = all(new[enum][k] == old[enum][k] for k in ('matrix', 'chroma', 'segments', 'points', 'bounds', 'corrections', 'gains'))
        assert same == (enum not in CHANGED), enum
        assert new[enum]['gain_source'] == old[enum]['gain_source']
        assert ('transfer' in new[enum]) == (enum in CHANGED)


def test_changed_rows_fit_the_film_recipe_limits(profiles):
    new, _ = profiles
    for enum in CHANGED:
        row = new[enum]
        assert all(-4096 <= v <= 4095 for v in row['matrix'] + row['chroma'])
        assert len(row['points']) == 28 and sum(2 ** e for e in row['segments']) == 256
        assert 0 <= min(row['points']) and max(row['points']) <= 16383
        assert all(b >= a for a, b in zip(row['points'], row['points'][1:])), enum


def test_reala_ace_tone_is_x100t_provia(profiles, context):
    """REALA ACE uses X100VI's PROVIA curve, so relative to PROVIA it is X100T's PROVIA curve."""
    assert max(abs(a - b) for a, b in zip(profiles[0][18]['points'], context[2]['points'])) <= 2


def test_m51_adapter_reproduces_its_pin():
    qualified = json.loads((DEV / 'reports/film-processing/build-m51-reproduction/manifest.json').read_text())
    assert qualified['region_sha256'] == 'f53c8791b66e978528adcc6af143a110e80f22c6b8adbf5f09e10839326f0914'
    assert 'relative=False reproduces the M51 adapter' in (DEV / 'src/x100t_dev/film_processing_mod.py').read_text()


# ---------------- recorded evidence ----------------
def test_transfer_method_beats_the_direct_port_on_every_held_out_film():
    assert METHOD['summary']['m52_better_on_every_film'] is True
    assert set(METHOD['films']) == set(film_transfer.SHARED)
    for rows in METHOD['films'].values():
        assert rows['relative curve, matrix and chroma (M52)']['dE76_mean'] < rows['direct (M51 method)']['dE76_mean']


@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


def test_stock_output_unchanged_and_memory_unchanged():
    assert all(EVIDENCE['films'][slug]['identical'] for slug in ('provia', 'velvia', 'astia', 'classic-chrome', 'pro-neg-hi',
                                                                 'pro-neg-std', 'monochrome', 'mono-ye', 'mono-r', 'mono-g', 'sepia'))
    assert EVIDENCE['memory']['mod_image'] == 299428 and EVIDENCE['memory']['adapter'] == 5420


# ---------------- inventory ----------------
def test_film_inventory_counts_and_classes():
    assert INVENTORY['counts'] == dict(stock=11, added_in_picker=9, added_editor_only=1, card_slots=16)
    films = INVENTORY['films']
    assert all('physical camera verification unavailable' in f['accuracy'] for f in films)
    assert all('original approximation' in f['accuracy'] for f in films if f['origin'] == 'added')
    assert not any('reference matched' in c for f in films for c in f['accuracy'])
    assert {f['slug'] for f in films if f.get('changed_in_m52')} == {'eterna', 'bleach-bypass', 'nostalgic-neg', 'reala-ace'}


def test_feature_inventory_classes_unchanged_from_m51():
    old = json.loads((DEV / 'reports/m51-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['milestone'] == 'M52' and new['counts'] == old['counts'] and new['total'] == 65
    assert {r['name']: r['status'] for r in new['features']} == {r['name']: r['status'] for r in old['features']}
