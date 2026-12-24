# SPDX-License-Identifier: GPL-2.0-or-later
"""M53 host tier: DUPLICATE RECIPE and DELETE RECIPE (mod/x100t_fx_recipes.c, x100t_fx_settings.c, fx_menu.py), the
save-media harness fix (still_effects.py), the memory layout, and the recorded M53 evidence in reports/m53-prov
(X100T_M53_NATIVE_RECIPE_EDITOR.md, X100T_M53_PERSISTENCE.md). No emulator run, no camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu, memory_layout as ml, still_effects  # noqa: E402

P = DEV / 'reports/m53-prov'
EVIDENCE = json.loads((P / 'm53.json').read_text())
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text()
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text()
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text()


# ---------------- the operations ----------------
def test_two_rows_with_their_own_settings():
    # M64 correction: UPDATE RECIPE is a third row (setting 0x400, tests/test_m64_recipe_update.py); these two are unchanged.
    assert [row[:2] for row in fx_menu.MANAGE_ROWS[:2]] == [('DUPLICATE RECIPE', 'DUPLICATE RECIPE OK?'), ('DELETE RECIPE', 'DELETE RECIPE OK?')]
    assert [row[2] for row in fx_menu.MANAGE_ROWS[:2]] == [fx_menu.FIRST_SETTING + 10, fx_menu.FIRST_SETTING + 11]
    assert [row[0] for row in fx_menu.MANAGE_ROWS] == ['DUPLICATE RECIPE', 'DELETE RECIPE', 'UPDATE RECIPE']
    # M57 correction: the entries look the action rows up in one table (x100t_fx_setting_slots, A at 0x3e8-0x3eb).
    assert ENTRY.count('    SLOT r') == 4 and ENTRY.count('cmp r12, #0xfe') == 4
    assert '0, 1, 2, 3, 4, 5, 6, 7, A, A, A, A,' in SETTINGS
    assert 'setting == FX_DUPLICATE_SETTING || setting == FX_DELETE_SETTING' in SETTINGS


def test_delete_uses_the_located_stock_request_and_verifies():
    assert still_effects.STORAGE_DELETE == 0x99a4a8
    assert 'storage_request_delete_path=STORAGE_DELETE' in (DEV / 'src/x100t_dev/still_effects.py').read_text()
    body = RECIPES[RECIPES.index('static void deleted(int status)'):]
    assert 'storage_open_file_async(delete_probed, path, 0)' in body          # the file must fail to open afterwards
    assert 'manage_done(MAN_STILL_THERE)' in RECIPES


def test_delete_refuses_a_favorite_and_duplicate_only_reads_the_original():
    run = RECIPES[RECIPES.index('void fx_manage_run('):]
    assert 'favorite_of(library_files[manage_position]) >= 0' in run and 'manage_done(MAN_FAVORITE)' in run
    dup = RECIPES[RECIPES.index('static void duplicate_opened('):RECIPES.index('/* DELETE: the file must be gone')]
    assert 'storage_read_async_wrapper' in dup and 'storage_write_file_async' not in dup
    assert 'storage_open_file_async(save_probed, path, 0)' in RECIPES       # the save route: never replaces a file


def test_manage_state_block_fits_and_nothing_overlaps():
    assert (0x2a00, 0x200, 'x100t_fx_manage (duplicate, delete)', 'recipe management', 'boot') in ml.STATE_BLOCKS
    # M57 correction: live values and the DATE STAMP report follow; M58: then x100t_fx_quality; M87: then the shooting options
    assert ml.check_state_blocks() == 0x2d00
    assert still_effects.MANAGE_WORDS * 4 == 0x200


def test_save_media_powers_off_first_unless_asked_or_cut():
    source = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert "power_off = args.halt or (args.save_media and not args.live_snapshot and 'cut' not in report)" in source
    assert "'--live-snapshot'" in source


# ---------------- recorded evidence ----------------
@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


def test_memory_cost_recorded():
    assert EVIDENCE['memory']['mod_image'] - 299428 == EVIDENCE['memory']['cost'] > 0
    assert 0x50000 - EVIDENCE['memory']['mod_image'] >= 20000


def test_feature_inventory_counts_unchanged_classes_only_where_recorded():
    old = json.loads((DEV / 'reports/m52-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['milestone'] == 'M53' and new['total'] == old['total'] == 65
    assert new['counts'] == old['counts']
    assert {r['name']: r['status'] for r in new['features']} == {r['name']: r['status'] for r in old['features']}
