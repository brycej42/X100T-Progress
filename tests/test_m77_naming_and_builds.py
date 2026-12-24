# SPDX-License-Identifier: GPL-2.0-or-later
"""M77: naming at creation (NEW RECIPE on NAME RECIPE), the experimental build selection and the recorded runs
(X100T_M77_RECIPE_INTEGRATION.md, X100T_M77_EXPERIMENTAL_EMULATOR.md)."""
import json
import re
from pathlib import Path

from x100t_dev import fx_menu

DEV = Path(__file__).resolve().parents[1]
PROV = DEV / 'reports/m77-prov'
ENTRY_C = (DEV / 'mod/x100t_text_entry.c').read_text()
ENTRY_H = (DEV / 'mod/x100t_text_entry.h').read_text()
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text()


def body(source, signature):
    start = source.index(signature)
    return source[start:source.index('\n}\n', start)]


def test_page_is_name_recipe_with_new_recipe_first():
    assert fx_menu.TEXT_PAGE == 'NAME RECIPE' and fx_menu.TEXT_NEW_RECIPE == 'NEW RECIPE'
    assert '#define TEXT_NEW 1u' in ENTRY_H
    commit = body(ENTRY_C, 'void fx_text_commit(')
    assert 'if (key == 0) {' in commit and 'T[TEXT_POSITION] = TEXT_NEW;' in commit      # M87 correction (2026-12-23): T is x100t_fx_text, or CUSTOM SETTING NAMES' block
    assert 'fx_rename_name(key - 1, name, limit(OF_PAGE))' in commit


def test_set_refuses_duplicates_before_any_request():
    commit = body(ENTRY_C, 'void fx_text_commit(')
    taken = commit.index('fx_name_taken(')
    assert taken < commit.index('fx_save_named_request(') and taken < commit.index('fx_rename_request(')
    assert 'refuse(OF_PAGE_ TEXT_DUPLICATE);' in commit and 'TEXT_DUPLICATE = -64' in ENTRY_H


def test_named_save_uses_the_save_route_and_never_an_existing_file():
    request = body(RECIPES, 'int fx_save_named_request(')
    assert 'fx_recipe_save_prepare();' in request and 'fx_recipe_save_request();' in request
    assert 'rename_character(name[i])' in request and 'length >= RENAME_BYTES' in request
    run = body(RECIPES, 'void fx_recipe_save_run(')
    assert 'serialize_titled(save_name, 0, 0u)' in run and 'storage_open_file_async(save_probed, path, 0);' in run
    # the existing-file probe of M50 is unchanged: a name that opens is never replaced
    assert 'save_done(SAVE_EXISTS);' in body(RECIPES, 'static void save_probe_closed(')
    assert 'fx_text_saved(status);' in body(RECIPES, 'static void save_done(')


def test_name_lookup_compares_whole_cached_names():
    taken = body(RECIPES, 'int fx_name_taken(')
    assert 'rename_lengths[position] != (int)length' in taken and '(int)position == except' in taken


def test_recipe_list_publishes_new_recipe_plus_the_library():
    assert 'for (i = 0; i <= library_count; ++i) {' in RECIPES
    assert 'children[(library_count + 1) * 2] = MENU_END;' in RECIPES
    assert 'if (x100t_fx_text[TEXT_PAIR + 1]) {' in RECIPES


def test_loader_build_selection():
    loader = (DEV / 'experimental/m63_loader/loader.py').read_text()
    assert re.search(r"'5': \('m77/pkg5', 'd24b69cf42a860e4231085d1ee385b76f4d4c6e3c3a4cb1ef699317cc18776ac'\)", loader)
    assert "DEFAULT_BUILD = '4'" in loader
    run = (DEV / 'experimental/m63_loader/run.py').read_text()
    assert "--access-point needs experimental build 5" in run


def test_recorded_naming_runs():
    """The final plan (plan-name2, with the M77 numbering fix) on build 4, and three of its runs on build 5."""
    runs = json.loads((PROV / 'name-runs.json').read_text())
    for prefix in ('m77-n2-', 'm77-n25-'):
        new = runs[prefix + 'new']
        assert list(new['added']) == ['REC00001.JSN'] and '"name": "NIGHT 1"' in new['added']['REC00001.JSN']
        assert new['changed'] == [] and new['missing'] == []
        twice = runs[prefix + 'twice']
        assert sorted(twice['added']) == ['REC00001.JSN', 'REC00002.JSN']
        assert '"name": "NIGHT 1"' in twice['added']['REC00001.JSN'] and '"name": "NIGHT 2"' in twice['added']['REC00002.JSN']
        assert -64 in [p['status'] for p in twice['peeks']]       # NIGHT 1 again: refused, nothing written for it
        assert runs[prefix + 'street']['changed'] == ['A_STREET.JSN'] and runs[prefix + 'street']['added'] == {}
    for name, status in (('m77-n2-dup', -64), ('m77-n2-empty', -61), ('m77-n2-rename-dup', -64)):
        assert runs[name]['added'] == {} and runs[name]['changed'] == [], name
        assert runs[name]['peeks'][-1]['status'] == status, name
    assert runs['m77-n2-cancel']['added'] == {} and runs['m77-n2-cancel']['changed'] == []
    assert list(runs['m77-n2-max']['added']) == ['REC00001.JSN']
    assert '"name": "' + 'W' * 24 + '"' in runs['m77-n2-max']['added']['REC00001.JSN']
    for name, run in runs.items():
        assert run['error'] is None and run['missing'] == [], name


def test_inventory_keeps_65_and_ledger_78():
    inventory = json.loads((PROV / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert inventory['total'] == 65 and inventory['changes'] == []
    assert inventory['updated'] == ['AUTO-UPDATE CURRENT / SAVE ALL / SAVE CURRENT AS NEW',
                                    'Recipes: library of up to 255 named recipes, 7 favorites on C1-C7']
    ledger = json.loads((PROV / 'integration_ledger.json').read_text(encoding='utf-8'))
    assert len(ledger['records']) == 78 and ledger['changed'] == ['INV-24', 'INV-27']
    blockers = json.loads((DEV / 'X100T_BLOCKER_DATABASE.json').read_text(encoding='utf-8'))
    # M78 correction (2026-12-11): the standing database moved to M78 and gained B-20 after B-18 and B-19
    # M79 correction (2026-12-15): the standing database moved to M79 (B-19 resolved upstream, B-20 closed as stock
    # AUTO POWER OFF); it still ends B-18, B-19, B-20 and adds no blocker
    # M80 correction (2026-12-15): the standing database moved to M80, which appends B-21, B-22 and B-23 after B-20
    # (X100T_M80_HANDOFF.md); B-18, B-19, B-20 stay in place, so they are checked at positions 18-20
    # M81 correction (2026-12-16): the standing database moved to M81, which appends B-24 and B-25 after B-23
    # (X100T_M81_HANDOFF.md); B-18, B-19, B-20 stay at positions 18-20 and the M80 count is kept as the prefix length
    ids = [b['id'] for b in blockers['blockers']]
    # M82 correction (2026-12-16): the standing database moved to M82, which appends B-26 after B-25
    # (X100T_M82_HANDOFF.md); B-18, B-19, B-20 stay at positions 18-20 and the M80 count is kept as the prefix length
    # M83 correction (2026-12-17): the standing database moved to M83 (B-26 resolved, B-15 narrowed; X100T_M83_HANDOFF.md),
    # which adds and removes no blocker, so the count and positions are unchanged
    # M85 correction (2026-12-19): the standing database is generated by reports/m85_tools/blockers.py at M85, which
    # appends B-27 and B-28 (recorded in X100T_M84_BLOCKERS.md) after B-26 and removes none (X100T_M85_BLOCKERS.md)
    # M86 correction (2026-12-20): the standing database moved to M86 (regenerated by reports/m86_tools/blockers.py);
    # its 28 records are kept in order
    # M86 correction (2026-12-22): M86 appends B-29 (resized phone copies) and removes none
    # M87 correction (2026-12-23): M87 appends B-30 (the optical finder, split from B-15) and B-31, and removes none
    assert blockers['milestone'] == 'M87' and len(ids) == 31 and ids[17:20] == ['B-18', 'B-19', 'B-20']
    assert ids[26:] == ['B-27', 'B-28', 'B-29', 'B-30', 'B-31']
    assert ids[:23] == ['B-%02d' % i for i in range(1, 24)]
