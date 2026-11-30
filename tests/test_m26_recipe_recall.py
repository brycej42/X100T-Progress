# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 4: editor-written recipes recalled through C1-C7 in fresh X100T emulator boots.

Runs are produced by reports/m26_tools/recipe_recall_batch.py through the existing custom_run harness (each is a real
emulated boot of reports/custom-run/build7 that recalls one slot by native keys; scrolling to slot k also recalls the
slots above it, so each run's final state is slot k's recall). Oracles:
  * differential: editor-written files reproduce the stock-setting readback recorded from the hand-written
    reference files (reports/native-recipes/singles.json -> reports/custom-run/tone-key{k});
  * stock menu rule: without an ISO, DR200/DR400 are disabled at the live ISO, so those recalls are refused and
    rolled back to the stock slot exactly (readback film == the slot's stock film); DR100 applies;
  * direct: with an allowed ISO, the editor's film and dynamic-range values arrive as stock's film value and DR
    choice value; DR400 at ISO 500 is refused.
Emulator evidence only; says nothing about a physical camera."""
import json
from pathlib import Path

import pytest

from x100t_dev import recipe_editor as E
from x100t_dev.custom_run import SLOTS

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m26-prov/recipe-recall'
DR_VALUE = {'DR100': 1, 'DR200': 2, 'DR400': 3}
SINGLES = [dict(color=2), dict(color=-2), dict(sharpness=2), dict(highlight=2), dict(shadow=-2), dict(high_iso_nr=2), dict()]
MIXED = [('Classic Chrome', 'DR400'), ('Pro Neg. Hi', 'DR200'), ('Monochrome', 'DR100'), ('Astia', 'DR400')]
ISO_SET = [('Classic Chrome', 'DR400', 800), ('Pro Neg. Hi', 'DR200', 400), ('Astia', 'DR400', 1600),
           ('Velvia', 'DR200', 3200), ('Monochrome', 'DR400', 500)]
ISO_REFUSED = {5}
NO_SHOT = {4}         # ISO 3200: shots at ISO >= 2500 stop at the unmodeled 0xfff30004 (CLAUDE_HANDOFF.md)
# The tone-key references predate the kelvin and white-balance-shift readback fields; compare on the shared keys.
SHARED = {'film', 'film_set', 'color', 'sharpness', 'highlight', 'shadow', 'nr', 'dr', 'wb'}


def run(name):
    path = RUNS / name / 'run.json'
    assert path.exists(), '%s has not been run (reports/m26_tools/recipe_recall_batch.py)' % name
    return json.loads(path.read_text())


def test_recorded_specs_are_the_editor_output(tmp_path):
    card = E.CardLayout(tmp_path / 's')
    for k, extra in enumerate(SINGLES, 1):
        card.save(k, 'C%d.JSN' % k, E.Recipe(name='T', film_simulation='Velvia', **extra))
    assert json.loads((PROV / 'editor-singles.json').read_text()) == card.card_spec()
    card = E.CardLayout(tmp_path / 'm')
    for k, (film, dr) in enumerate(MIXED, 1):
        card.save(k, 'M%d.JSN' % k, E.Recipe(name='M%d' % k, film_simulation=film, dynamic_range=dr))
    assert json.loads((PROV / 'editor-mixed.json').read_text()) == card.card_spec()
    card = E.CardLayout(tmp_path / 'i')
    for k, (film, dr, iso) in enumerate(ISO_SET, 1):
        card.save(k, 'I%d.JSN' % k, E.Recipe(name='I%d' % k, film_simulation=film, dynamic_range=dr, iso=iso))
    assert json.loads((PROV / 'editor-iso.json').read_text()) == card.card_spec()


@pytest.mark.parametrize('slot', range(1, 8))
def test_editor_recipe_recall_matches_hand_written_reference(slot):
    got, ref = run('m26-ed-key%d' % slot), run('tone-key%d' % slot)
    assert got['failure'] is None, got['failure']
    assert 'editor-singles.json' in str(got['arguments'])
    assert got['store']['recipe_status'][:3] == [7, 7, 0]           # assigned, loaded, refused
    assert set(got['store']['readback']) & set(ref['store']['readback']) == SHARED
    assert {k: got['store']['readback'][k] for k in SHARED} == {k: ref['store']['readback'][k] for k in SHARED}
    assert got['store']['iso']['result']['rolled_back'] == 0


@pytest.mark.parametrize('slot', range(1, len(MIXED) + 1))
def test_editor_dr_without_iso_follows_the_stock_menu_rule(slot):
    film, dr = MIXED[slot - 1]
    got = run('m26-ed-mix%d' % slot)
    assert got['failure'] is None, got['failure']
    st = got['store']
    assert st['recipe_status'][:3] == [4, 4, 0]
    assert st['recipes'][slot - 1][1] == E.FILMS[film][0]            # the mod parsed the editor's film exactly
    result, rb = st['iso']['result'], st['readback']
    assert result['recalls'] == slot
    if dr == 'DR100':
        assert result['accepted'] and rb['film'] == E.FILMS[film][0] and rb['dr'] == 1
    else:                                                            # refused: the stock slot, exactly
        assert result['accepted'] == 0 and rb['film'] == SLOTS[slot][0] and rb['dr'] == 1


def test_mixed_rollbacks_are_counted():
    result = run('m26-ed-mix4')['store']['iso']['result']
    assert result['rolled_back'] == 3                                # slots 1, 2 and 4; slot 3 (DR100) applied


@pytest.mark.parametrize('slot', range(1, len(ISO_SET) + 1))
def test_editor_film_and_dr_reach_stock_with_an_allowed_iso(slot):
    film, dr, iso = ISO_SET[slot - 1]
    got = run('m26-ed-iso%d' % slot + ('-noshot' if slot in NO_SHOT else ''))
    assert got['failure'] is None, got['failure']
    st = got['store']
    assert st['recipe_status'][:3] == [5, 5, 0]
    result, rb = st['iso']['result'], st['readback']
    if slot in ISO_REFUSED:
        assert result['accepted'] == 0 and rb['film'] == SLOTS[slot][0]
    else:
        assert result['accepted'] and rb['film'] == E.FILMS[film][0] and rb['dr'] == DR_VALUE[dr]


def test_recall_runs_differ_from_each_other():
    """Guard against a vacuous pass: the recalls do not all leave the same state."""
    states = {json.dumps(run('m26-ed-key%d' % k)['store']['readback'], sort_keys=True) for k in range(1, 8)}
    assert len(states) >= 6
    states = {json.dumps(run('m26-ed-iso%d' % k + ('-noshot' if k in NO_SHOT else ''))['store']['readback'], sort_keys=True)
              for k in range(1, 6)}
    assert len(states) == 5


def test_iso3200_shot_hits_the_known_unmodeled_register():
    """The shot run is kept: it stops at the documented limitation, after the recall completed."""
    got = run('m26-ed-iso4')
    assert 'unmodeled MMIO write4 at 0xfff30004' in got['failure']
    assert got['store']['iso']['result']['complete'] == 1 and got['store']['readback']['film'] == 3
