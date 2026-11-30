# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 Gate 3: FujiMod hide-films for card films, in the X100T emulator (replay tier).

Runs (reports/custom-run/m28-hf-*) are fresh emulated boots with the modified mod (mod/x100t_fx_recipes.c: card rows
publish after SETTINGS.JSN, skipping IDs in {"films": {"hidden": [...]}} except the film the camera is set to).
Cards are reports/native-recipes/base1.json (card films 200, 201, 202 -> values 24, 25, 26; recipes C1-C6) with only
SETTINGS.JSN changed (reports/m28-prov/hide-films/). still_effects reports `pickers`: each film picker's keys.
Regression: the same mod with no "films" key reproduces recorded runs. Emulator evidence only; no camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
SPECS = DEV / 'reports/m28-prov/hide-films'
CARDS = {200: 24, 201: 25, 202: 26}
PICKERS = ('shooting menu', 'Fn', 'custom', 'Q')


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None, r['failure']
    return r


def cards_in(picker_keys):
    return {v for v in picker_keys if v in CARDS.values()}


def test_specs_differ_from_base1_only_in_settings():
    base = json.loads((DEV / 'reports/native-recipes/base1.json').read_text())
    for name, hidden in (('none', None), ('hide201', [201]), ('hideall', [200, 201, 202]), ('hide200', [200])):
        spec = json.loads((SPECS / (name + '.json')).read_text())
        assert {k: v for k, v in spec.items() if not k.endswith('SETTINGS.JSN')} == {k: v for k, v in base.items() if not k.endswith('SETTINGS.JSN')}
        settings = json.loads(spec['FUJIMOD/SETTINGS.JSN'])
        assert settings['recipes'] == json.loads(base['FUJIMOD/SETTINGS.JSN'])['recipes']
        assert settings.get('films', {}).get('hidden') == hidden


def test_no_hidden_set_publishes_every_card_film_in_every_picker():
    r = run('m28-hf-none-c4')
    for name in PICKERS:
        assert cards_in(r['pickers'][name]) == {24, 25, 26}, name


def test_no_hidden_set_reproduces_the_recorded_card_film_recall():
    new, old = run('m28-hf-none-c4'), run('base1-c4')
    assert new['store']['readback'] == old['store']['readback']
    assert new['store']['recipe_status'] == old['store']['recipe_status']
    assert new['loaded']['card_valid'] == 0b111                    # recipe_status above includes FILMS_LOADED (base1-c4 predates card_valid)
    assert new['patches'] == old['patches']                       # the JPEG patch means are unchanged


@pytest.mark.parametrize('name,hidden_values', [('m28-hf-hide201-c2', {25}), ('m28-hf-hideall-c1', {24, 25, 26}),
                                                ('m28-hf-hide200', {24})])
def test_hidden_card_films_leave_every_picker_but_still_load(name, hidden_values):
    r = run(name)
    for picker in PICKERS:
        assert cards_in(r['pickers'][picker]) == {24, 25, 26} - hidden_values, picker
    assert r['loaded']['card_valid'] == 0b111                      # every card film still loads


def test_stock_rows_are_untouched_by_hiding():
    none, every = run('m28-hf-none-c4'), run('m28-hf-hideall-c1')
    for picker in PICKERS:
        assert [k for k in every['pickers'][picker]] == [k for k in none['pickers'][picker] if k not in CARDS.values()]


def test_recipe_naming_a_hidden_film_still_applies():
    r = run('m28-hf-hide201-c2')                                    # C2 uses card 201 (value 25)
    assert r['store']['readback']['film'] == 25 and r['store']['readback']['film_set'] == 25
    assert r['store']['readback'] == run('base1-c2')['store']['readback']


def test_invalid_entries_hide_nothing():
    r = run('m28-hf-bad')                                           # "201" (a string), 999, 199, 5, 7, -1, 2.5
    for picker in PICKERS:
        assert cards_in(r['pickers'][picker]) == {24, 25, 26}, picker
    assert r['pickers'] == run('m28-hf-none-c4')['pickers']


def test_the_selected_film_keeps_its_row():
    r = run('m28-hf-hide200-selected')                              # C1 recall sets film 24 (card 200), then reload
    assert r['store']['readback']['film'] == 24
    after = r['reload_pickers'][-1]
    for picker in PICKERS:
        assert 24 in after[picker], picker
    assert all(24 not in run('m28-hf-hide200')['pickers'][p] for p in PICKERS)


@pytest.mark.parametrize('new,old', [('m28-rr-key7', 'm26-ed-key7'), ('m28-rr-iso1', 'm26-ed-iso1'),
                                     ('m28-rr-mix1', 'm26-ed-mix1'), ('m28-rr-iso5', 'm26-ed-iso5')])
def test_recipe_system_unchanged_by_the_mod_change(new, old):
    a, b = run(new), run(old)
    assert a['store']['readback'] == b['store']['readback']
    assert a['store']['iso']['result'] == b['store']['iso']['result']
    assert a['store']['recipe_status'] == b['store']['recipe_status']


# ---------------- Gate 4: command-dial semantics observed in the emulator ----------------
def test_dial_probe_steps_two_q_rows_per_modeled_detent():
    """reports/qfn/dial1 and dial2 (provisional dial, cycle sign: increase = -1) against the Q list order read from
    the running board (m28-hf-none-c4 'pickers', card rows excluded): every modeled detent moves the Q selection two
    rows, an increase detent toward the start of the list. Physical rotation sense is NOT determined here."""
    order = [k for k in run('m28-hf-none-c4')['pickers']['Q'] if k not in CARDS.values()]
    steps = []
    for probe in ('dial1', 'dial2'):
        rows = json.loads((DEV / 'reports/qfn' / probe / 'run.json').read_text())['rows']
        for prev, cur in zip(rows, rows[1:]):
            steps.append((cur['detents'], order.index(cur['fsim']) - order.index(prev['fsim'])))
    assert steps and all(move == -2 * detents for detents, move in steps), steps
