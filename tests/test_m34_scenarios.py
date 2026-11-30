# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 replay tier: direct picks from pickers while a hidden film is current (Gate 1), the exchange-format card in the
emulator (Gate 2), and the watched section-table boot (Gate 5). `fsim` in a STATE row is the live film setting; the
mod's readback is the last recall. No camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m34-prov'
SEPIA, BG, CARD201, CARD202 = 5, 10, 25, 26
SEPIA_PLANE = '438aea53072058f7'


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    assert len({tuple(v) for v in r['pickers'].values()}) == 1          # all four pickers carry the same rows
    return r


def live(r):
    return [s['fsim'] for s in r['states']]


def test_cancel_keeps_the_hidden_film():
    r = run('m34-pick-cancel')
    assert live(r) == [SEPIA, SEPIA] and r['shots'][0]['plane'][:16] == SEPIA_PLANE
    assert SEPIA in r['pickers']['shooting menu']


def test_direct_pick_moves_off_the_hidden_film():
    r = run('m34-pick-up')
    assert live(r) == [SEPIA, BG, BG] and r['shots'][0]['plane'][:16] != SEPIA_PLANE


def test_known_hidden_row_lingers_after_a_direct_pick():
    """M34 finding, recorded in the M34 runs: rows rebuilt on recall and load only, so after a direct pick away from a hidden
    film its row stayed listed. Fixed in M35 (rows follow on every menu/popup close); these recorded runs stay as the
    pre-fix evidence, and test_m35_scenarios checks the fixed behavior."""
    assert SEPIA in run('m34-pick-up')['pickers']['shooting menu']


def test_picking_the_lingering_hidden_row_back():
    r = run('m34-pick-up-back')
    assert live(r) == [SEPIA, BG, SEPIA] and r['shots'][0]['plane'][:16] == SEPIA_PLANE


def test_q_menu_shows_and_leaves_the_hidden_film():
    r = run('m34-pick-q-dial')
    assert live(r) == [CARD201, CARD201]                 # one DIAL-1 = two rows (emulator detent, M29-M30), 5 -> 24 -> 25
    order = r['pickers']['Q']
    assert order.index(CARD201) - order.index(SEPIA) == 2


@pytest.mark.parametrize('name,film,present,absent', [('m34-exchange-c3', CARD202, [CARD202, 24, CARD201], [0, SEPIA]),
                                                      ('m34-exchange-c5', CARD201, [24, CARD201], [0, SEPIA, CARD202])])
def test_exchange_card_in_the_emulator(name, film, present, absent):
    r = run(name)
    rows = r['pickers']['shooting menu']
    assert live(r) == [film] and all(v in rows for v in present) and not any(v in rows for v in absent)
    res = r['store']['iso']['result']
    assert res['complete'] == 1 and res['rolled_back'] == 0 and res['accepted'] == res['requested']


def test_editor_card_recipe_image_equals_the_hand_written_one():
    assert run('m34-exchange-c3')['photos'][0]['sha256'] == run('m33-fix-hide3-c3')['photos'][0]['sha256']


def test_section_table_is_not_written_after_its_load():
    d = json.loads((PROV / 'directory-table/directory.json').read_text())
    assert d['violation'] is None and d['pointer'] == '0x408a0040'
    writes = {k: v for k, v in d['writers'].items() if not k.startswith('cpu-fetch')}
    entries_end = 0x8A0040 + 0x24 * 9                      # entries 0-7 and the -1 terminator
    for key, w in writes.items():
        lo = int(w['first'], 16)
        if key.startswith('model-bus-write pc=None pointer'):
            assert lo == 0x8A0000 and w['bytes'] == 0x20000      # the one load that brings the table in
        else:
            assert lo >= entries_end, key                         # 0x8A0188 (CPU) and 0x8A0400 (section 4) lie past it
