# SPDX-License-Identifier: GPL-2.0-or-later
"""M78 section 8: duplicate-name semantics of NAME RECIPE (X100T_M78_RECIPE_STORAGE.md). A recipe is identified by its
file; a SET that keeps a recipe's own name is never refused as another recipe's duplicate, a changed or new name that
another recipe holds still is. Recorded runs: each case on plan-name2 (M77) and plan-m78."""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
ENTRY_C = (DEV / 'mod/x100t_text_entry.c').read_text()
RUNS = json.loads((DEV / 'reports/m78-prov/name-runs.json').read_text())
DUPLICATE = json.loads((DEV / 'reports/m78-prov/cards/duplicate.json').read_text())


def test_own_name_is_checked_before_the_duplicate_lookup():
    own = ENTRY_C[ENTRY_C.index('static int own_name('):]
    own = own[:own.index('\n}\n')]
    assert 'position == TEXT_NEW' in own and 'fx_rename_name(position - 2u, name, limit(OF_PAGE)) != (int)n' in own      # M87 correction (2026-12-23): OF_PAGE names one of two pages
    assert '!own_name(OF_PAGE_ position, n) && fx_name_taken(edit(OF_PAGE), n, position == TEXT_NEW ? -1 : (int)position - 2)' in ENTRY_C


def test_duplicate_card_holds_two_files_with_one_name():
    a, e = DUPLICATE['FUJIMOD/RECIPES/A_STREET.JSN'], DUPLICATE['FUJIMOD/RECIPES/E_DUP.JSN']
    assert a == e and '"name": "STREET 400"' in a


def outcome(name):
    run = RUNS[name]
    assert run['error'] is None and run['missing'] == [] and run['added'] == {} and run['changed'] == {}, name
    last = run['peeks'][-1]
    return last['status'], last['renames'], last['refused']


def test_recorded_duplicate_cases():
    # unchanged name, unique on the card: accepted on both plans (the rewritten file is byte-identical)
    assert outcome('m78-n77-same') == outcome('m78-n78-same') == (0, 1, 0)
    # unchanged name another file also holds: the M77 defect (refused -64), accepted on plan-m78 (A and E rows)
    assert outcome('m78-n77-same-dup') == outcome('m78-n77-same-dup-e') == (-64, 0, 1)
    assert outcome('m78-n78-same-dup') == outcome('m78-n78-same-dup-e') == (0, 1, 0)
    # a changed name, or NEW RECIPE, equal to another recipe's: refused on both, nothing written
    for case in ('change-dup', 'new-dup'):
        assert outcome('m78-n77-' + case) == outcome('m78-n78-' + case) == (-64, 0, 1), case
    # a trailing space: refused before the lookup on both
    assert outcome('m78-n77-edge-dup') == outcome('m78-n78-edge-dup') == (-62, 0, 1)
