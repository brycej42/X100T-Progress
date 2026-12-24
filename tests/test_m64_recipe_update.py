# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 host tier: UPDATE RECIPE (mod/x100t_fx_recipes.c, x100t_fx_settings.c, x100t_still_entry.S, fx_menu.py,
still_effects.py, memory_layout.py; X100T_M64_RECIPE_UPDATE.md). The operation order and its refusals are checked in
the source; the emulator runs are reports/m64_tools/update_jobs.py, checked by update_check.py. No camera."""
import re
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import custom_run, fx_menu, memory_layout as ml, still_effects  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from m87_sources import without  # noqa: E402

RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text()
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text()
HEADER = (DEV / 'mod/x100t_fx_settings.h').read_text()
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text()


def body(name, end=None):
    start = RECIPES.index(name)
    return RECIPES[start:RECIPES.index(end, start) if end else len(RECIPES)]


# ---------------- the row and its setting ----------------
def test_third_manage_row_with_its_own_setting_after_the_full_range():
    assert fx_menu.MANAGE_ROWS[2] == ('UPDATE RECIPE', 'UPDATE RECIPE OK?', fx_menu.UPDATE_SETTING)
    assert fx_menu.UPDATE_SETTING == 0x400 == 0x3e0 + 32          # the 32 IDs from 0x3e0 are all taken (M64: 0x3fe-0x3ff)
    assert '#define FX_UPDATE_SETTING 0x400u' in HEADER and '#define FX_SETTING_SPAN 128u' in HEADER     # M65 correction: span 128
    used = set(fx_menu.SETTING_IDS) | set(fx_menu.PAGE_SETTINGS) | {row[2] for row in fx_menu.MANAGE_ROWS[:2]}
    assert fx_menu.UPDATE_SETTING not in used


def test_entries_classify_the_wider_span_through_one_table():
    assert 'cmp r12, #128' in ENTRY and 'cmp r12, #48' not in ENTRY and 'cmp r12, #32' not in ENTRY     # M65 correction: span 128
    table = SETTINGS[SETTINGS.index('x100t_fx_setting_slots[FX_SETTING_SPAN] = {'):]
    table = table[table.index('{') + 1:table.index('};')]
    # M65 correction: the table has a development-only X100T_DIAGNOSTIC_CAPACITY branch; the default build is the #else branch.
    import re as _re
    # M87 correction (2026-12-23): the M87 options (default or not) take 0x414-0x426 of the spare slots, each under its own switch;
    # with the switches off the table is M86's (tests/m87_sources.py, tests/test_m87_shooting.py checks the switched one).
    table = without(table)
    table = _re.sub(r'#ifdef X100T_DIAGNOSTIC_CAPACITY.*?#else\n(.*?)#endif\n', r'\1', table, flags=_re.S)
    entries = [e.strip() for line in table.split('\n') for e in line.split('/*')[0].split(',') if e.strip()]
    # M66 correction: SETTING CONTROL's page 0x401 and policies 0x402-0x409 follow UPDATE RECIPE's 0x400.
    # M67 correction (2026-12-07): UNSELECT RECIPE (0x40a) and COMPARE WITH CURRENT (0x40b) are action rows (A) after the
    # policies (X100T_M67_ACTIVE_RECIPE.md).
    assert len(entries) == 128 and entries[32:42] == ['A', 'P'] + [str(v) for v in range(24, 32)]
    # M76 correction (2026-12-11): RENAME RECIPE (X100T_M76_RECIPE_NAMING.md): its rows 0x40c-0x40f (A), page 0x410 (P) and RECIPE row 0x411 (A).
    assert entries[42:44] == ['A', 'A'] and entries[44:48] == ['A'] * 4 and entries[48:50] == ['P', 'A'] and entries[50:] == ['FX_VIGNETTE', 'FX_SMOOTH_SKIN'] + ['S'] * 76  # M82 correction (2026-12-16): 0x413 is SMOOTH SKIN EFFECT (value 23), the next spare slot (X100T_M82_SMOOTH_SKIN.md); M79 correction (2026-12-15): 0x412 is VIGNETTE (value 22), the first spare slot (X100T_M79_NATIVE_VIGNETTE.md)
    assert 'setting == FX_DELETE_SETTING || setting == FX_UPDATE_SETTING' in SETTINGS


def test_rows_and_icons():
    assert (custom_run.DUPLICATE_ROW, custom_run.DELETE_ROW, custom_run.UPDATE_ROW, custom_run.CREATIVE_ROW) == (39, 40, 41, 42)
    assert custom_run.CREATIVE_ROW_NO_LIBRARY == 38       # unchanged: the manage rows are listed only with a recipe
    # M67 correction (2026-12-07): UNSELECT RECIPE and COMPARE WITH CURRENT follow UPDATE as actions and manage rows
    # (X100T_M67_ACTIVE_RECIPE.md); UPDATE's own entries are unchanged.
    assert 'ACTION_DELETE, ACTION_UPDATE, ACTION_UNSELECT,\n       ACTION_COMPARE };' in SETTINGS
    assert '#define MANAGE_ROWS 5' in SETTINGS and 'for (i = 0; i < MANAGE_ROWS; ++i)' in SETTINGS
    assert re.search(r'for \(k = 0; k < 3; \+\+k\) \{\s+/\* M53: DUPLICATE RECIPE, DELETE RECIPE; M64: UPDATE RECIPE', RECIPES)


# ---------------- state ----------------
def test_update_block_fits_without_moving_any_other_block():
    assert (0x1400, 0x100, 'x100t_fx_update (M64 UPDATE RECIPE)', 'recipe management', 'boot') in ml.STATE_BLOCKS
    # M87 correction (2026-12-23): the shooting options' block (0x2cc0-0x2cff) follows the last one
    assert ml.check_state_blocks() == 0x2d00 and any(block[:2] == (0x2cc0, 0x40) for block in ml.STATE_BLOCKS)
    assert still_effects.MANAGE_WORDS * 4 == 0x200 and still_effects.UPDATE_WORDS * 4 == 0x100
    assert 'x100t_fx_update = {STATE + 0x1400:#x}' in (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert 'board.write_memory(STATE + 0x1400, update_plan(' in (DEV / 'src/x100t_dev/still_effects.py').read_text()


def test_update_plan_is_empty_without_a_menu():
    assert still_effects.update_plan(None) == bytes(4 * still_effects.UPDATE_WORDS)


# ---------------- the operation ----------------
def test_original_is_kept_on_the_card_before_the_file_is_replaced():
    read = body('static void update_read(int status)', 'static void update_did_read(')
    # M66 correction: the update passes the recipe's own values for SETTING CONTROL's GLOBAL groups.
    assert 'update_original[i] = text[i]' in read and 'serialize_titled(update_name, own ? own->values : 0, global)' in read
    assert 'update_bak_path();\n    storage_open_file_async(update_bak_opened, path, 1);' in read
    bak = body('static void update_bak_verified(int status)', 'static void update_bak_did_read(')
    # UPDATE.BAK read back equal to the original, only then is the recipe opened for writing
    assert bak.index('text[i] != update_original[i]') < bak.index('storage_open_file_async(update_replace_opened, path, 1)')
    assert 'manage_done(MAN_BACKUP)' in bak


def test_only_a_verified_file_replaces_the_row_and_failures_restore():
    replaced = body('static void update_replaced(int status)', 'static void update_replace_did_read(')
    assert replaced.index('text[i] != save_text[i]') < replaced.index('library[manage_position] = candidate')
    assert replaced.count('update_restore(MAN_VERIFY)') == 3
    assert 'x100t_fx_recipes[k] = candidate' in replaced            # C1-C7 that name the file follow it
    restore = body('static void update_restore(int status)', 'static void update_replaced(')
    assert 'storage_write_file_async' not in restore and 'storage_open_file_async(update_restore_opened, path, 1)' in restore
    assert 'storage_write_file_async(update_restore_did_write, handle, (int)update_length, update_original)' in RECIPES
    verified = body('static void update_restore_verified(int status)', 'static void update_restore_did_read(')
    assert 'manage_done(MAN_RESTORE)' in verified and 'update_clean(update_status)' in verified


def test_name_and_file_are_kept():
    take = body('static int update_take_name(int count)', '/* Last: UPDATE.BAK')
    assert 'member(0, count, "name")' in take and 'n >= UPDATE_NAME_BYTES' in take
    # the file name is the library row's; no new number is planned
    run = body('void fx_manage_run(')
    assert 'manage_kind == MANAGE_UPDATE' in run and 'storage_open_file_async(update_opened, path, 0)' in run
    # M66 correction: serialize_titled also takes the kept values and their mask (SETTING CONTROL).
    assert 'static unsigned int serialize_titled(const char *title, const unsigned char *keep, unsigned int keep_mask)' in RECIPES
    assert 'at = put_string(at, "name", title);' in RECIPES


def test_backup_is_never_listed_and_is_deleted_last():
    assert 'make_path("RECIPES\\\\", "UPDATE.BAK");' in RECIPES
    clean = body('static void update_clean(int status)', '/* The restore after')
    assert 'storage_request_delete_path(update_bak_deleted, path)' in clean


def test_refusals_before_and_at_run():
    prepare = body('void fx_manage_prepare(', 'void fx_manage_request(')
    assert 'manage_note(kind, "NO CARD", 0)' in prepare and 'manage_note(kind, "NO RECIPE", 0)' in prepare
    run = body('void fx_manage_run(')
    assert run.index('manage_done(MAN_NO_CARD)') < run.index('manage_kind == MANAGE_UPDATE')
    assert run.index('manage_done(MAN_NO_RECIPE)') < run.index('manage_kind == MANAGE_UPDATE')


def test_host_harnesses_define_the_update_block():
    for name in ('parser_host.c',):
        assert 'volatile unsigned int x100t_fx_update[64];' in (DEV / 'tests/host' / name).read_text()
