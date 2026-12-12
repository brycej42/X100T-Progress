# SPDX-License-Identifier: GPL-2.0-or-later
"""M67 active recipe, UNSELECT RECIPE and COMPARE WITH CURRENT (X100T_M67_ACTIVE_RECIPE.md,
X100T_M67_RECIPE_COMPARISON.md): the C sources that set and clear the active recipe, the refusal and read-only paths,
the menu rows and the state block. Emulator evidence: reports/m67_tools/recipe_runs.py."""
from pathlib import Path

from x100t_dev import custom_run, fx_menu, memory_layout

DEV = Path(__file__).resolve().parents[1]
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text().replace('\r\n', '\n')
HEADER = (DEV / 'mod/x100t_fx_settings.h').read_text().replace('\r\n', '\n')
PROFILES = (DEV / 'mod/x100t_fx_profiles.c').read_text().replace('\r\n', '\n')
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text().replace('\r\n', '\n')


def body(source, signature):
    start = source.index(signature)
    return source[start:source.index('\n}\n', start)]


def test_settings_ids_follow_the_policies():
    assert '#define FX_UNSELECT_SETTING 0x40au' in HEADER and '#define FX_COMPARE_SETTING 0x40bu' in HEADER
    assert (fx_menu.UNSELECT_SETTING, fx_menu.COMPARE_SETTING) == (0x40a, 0x40b)
    table = SETTINGS[SETTINGS.index('x100t_fx_setting_slots[FX_SETTING_SPAN] = {'):]
    # M76 correction (2026-12-11): RENAME RECIPE (X100T_M76_RECIPE_NAMING.md): its text-entry rows 0x40c-0x40f follow as action rows.
    assert 'A, P, 24, 25, 26, 27, 28, 29, 30, 31, A, A, A, A, A, A,' in table[:table.index('};')]


def test_rows_follow_creative_effects_without_moving_it():
    labels = [label for label, _, _ in fx_menu.SELECT_ROWS]
    assert labels == ['UNSELECT RECIPE', 'COMPARE WITH CURRENT']
    assert (custom_run.CREATIVE_ROW, custom_run.CREATIVE_ROW_NO_LIBRARY) == (42, 38)


def test_apply_sets_and_every_clearing_event_clears():
    apply = body(RECIPES, 'int fx_library_apply(')
    assert apply.rstrip().endswith('active_set(library_files[position]);       /* M67: the active recipe */\n    return 1;')
    forget = RECIPES[RECIPES.index('    library_count = 0;                  /* M49'):]
    assert forget.index('active_set(0);') < forget.index('publish_library();')
    delete = body(RECIPES, 'static void delete_remove_row(void)')
    assert 'if (same_file(active_file, library_files[manage_position]))\n        active_set(0);' in delete
    recall = PROFILES[PROFILES.index('const struct fx_recipe *recipe = fx_recipe_for(from);'):]
    assert recall.index('if (!editing)\n        fx_recipe_active_clear();') < recall.index('if (!editing && !previewing)')


def test_unselect_refuses_unless_planned_on_the_active_file():
    prepare = body(RECIPES, 'static void unselect_prepare(int position)')
    assert prepare.count('x100t_fx_select[MAN_PLANNED] = 1;') == 1
    assert prepare.index('same_file(active_file, library_files[position])') < prepare.index('x100t_fx_select[MAN_PLANNED] = 1;')
    request = RECIPES[RECIPES.index('    if (kind == MANAGE_UNSELECT) {              /* M67: clears'):]
    request = request[:request.index('\n    }\n') + 6]
    assert 'report[MAN_STATUS] = (unsigned int)MAN_NOT_CURRENT;' in request and 'MAN_NOT_CURRENT = -51' in RECIPES
    assert request.count('active_set(0);') == 1 and 'fx_settings_changed' not in request and 'storage_' not in request


def test_compare_is_read_only():
    compare = body(RECIPES, 'static void compare_prepare(')
    for writer in ('storage_', 'fx_settings_changed', 'active_set', 'x100t_fx_values[i] =', 'APPLY_CURRENT_SETTINGS'):
        assert writer not in compare, writer
    request = RECIPES[RECIPES.index('    if (kind == MANAGE_COMPARE) {'):]
    assert request[:request.index('\n    }\n')].count('return;') == 1


def test_select_block_is_reserved():
    rows = {offset: (size, name) for offset, size, name, *_ in memory_layout.STATE_BLOCKS}
    assert rows[0x1800][0] == 0x200 and 'x100t_fx_select' in rows[0x1800][1]
