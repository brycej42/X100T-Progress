# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 3: hide-films for built-in films (IDs 0-23) in the X100T emulator (replay tier).

Runs reports/custom-run/m29-hb-* are fresh boots with mod/x100t_fx_recipes.c after the M29 change: base picker rows
are copied once and rebuilt on every publish without hidden built-in IDs (except the selected film; never all rows).
Cards: reports/native-recipes/base1.json with SETTINGS.JSN changed only (reports/m29-prov/hide-films/).
base1: C4 = Classic Chrome (13), C5 = Pro Neg. Hi (12), C6 = Pro Neg. Std (11); card films 200-202 = 24-26.
Emulator evidence only; no camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PICKERS = ('shooting menu', 'Fn', 'custom', 'Q')


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None, r['failure']
    return r


@pytest.fixture(scope='module')
def full():
    return run('m29-hb-none')['pickers']


def test_no_films_key_keeps_every_row(full):
    assert full == run('m28-hf-bad')['pickers']           # same rows as M28 with no effective hidden set
    for p in PICKERS:
        assert {13, 3, 0, 7, 24} <= set(full[p])


@pytest.mark.parametrize('name,hidden', [('m29-hb-cc-c4', {13}), ('m29-hb-mono', {5, 7, 8, 9, 10}), ('m29-hb-mixed', {13, 25})])
def test_hidden_rows_leave_every_picker_and_order_is_kept(full, name, hidden):
    got = run(name)['pickers']
    for p in PICKERS:
        assert got[p] == [k for k in full[p] if k not in hidden], (name, p)


def test_hiding_every_built_in_film_keeps_the_selected_one(full):
    r = run('m29-hb-allbuiltin')                           # IDs 0-23 hidden; the camera is set to film 1 (ASTIA)
    current = r['store']['readback']['film']
    assert current == 1
    for p in PICKERS:
        assert r['pickers'][p] == [current, 24, 25, 26]   # the selected film keeps its row; card films are not hidden


def test_hidden_film_still_applies_by_recipe_and_renders_the_same():
    r = run('m29-hb-cc-c4')                                # C4 = Classic Chrome, hidden
    assert r['store']['readback']['film'] == 13 and r['store']['readback']['film_set'] == 13
    old = run('base1-c4')
    assert r['store']['readback'] == old['store']['readback']
    assert r['patches'] == old['patches']                  # the JPEG is unchanged by hiding the row


def test_hidden_built_in_returns_when_selected_after_reload(full):
    r = run('m29-hb-cc-selected')                          # C4 recall sets 13, then RELOAD restores and re-filters
    after = r['reload_pickers'][-1]
    for p in PICKERS:
        assert after[p] == full[p], p                      # 13 is back (selected), order exact
    assert all(13 not in run('m29-hb-cc-c4')['pickers'][p] for p in PICKERS)


def test_card_hiding_and_recipes_unchanged_by_the_built_in_change():
    assert run('m29-hf-hide201-c2')['pickers'] == run('m28-hf-hide201-c2')['pickers']
    assert run('m29-hf-hide201-c2')['store']['readback'] == run('m28-hf-hide201-c2')['store']['readback']
    for new, old in (('m29-rr-key7', 'm26-ed-key7'), ('m29-rr-iso5', 'm26-ed-iso5')):
        a, b = run(new)['store'], run(old)['store']
        assert (a['readback'], a['iso']['result'], a['recipe_status']) == (b['readback'], b['iso']['result'], b['recipe_status'])


def test_tracker_changes_only_hide_films_with_evidence():
    a = json.loads((DEV / 'reports/m28-prov/fujimod_tracker_m28.json').read_text())
    b = json.loads((DEV / 'reports/m29-prov/fujimod_tracker_m29.json').read_text())
    before = {r['stable_id']: r['status'] for r in a['records']}
    after = {r['stable_id']: r['status'] for r in b['records']}
    changed = {k: (before[k], after[k]) for k in before if before[k] != after[k]}
    assert changed == {'current-upstream-115-2026-11-12:F37': ('NOT_IMPLEMENTED', 'EMULATOR_ONLY')}
    assert b['counts_m29']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4}
    hf = [r for r in b['records'] if r['stable_id'] == 'current-upstream-115-2026-11-12:F37'][0]
    assert {'test_m28_hide_films', 'test_m29_hide_builtin'} <= set(hf['emulator_tests'])
    assert 'No on-camera HIDE FILMS page' in hf['existing_x100t_evidence']
