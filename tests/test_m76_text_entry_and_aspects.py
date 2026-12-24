# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: native text entry and RENAME RECIPE, the Q menu's IMAGE SIZE picker, 17:6 / 2.35:1 / 7:6 and the -Oz memory
saving (X100T_M76_HANDOFF.md).

Source tests read the mod and host sources. Photograph and card tests read evidence collected from the experimental
qualification directory: reports/m76-prov/crops.json (reports/m76_tools/crops.py), asp-summary.jsonl, q4-summary.jsonl,
final-summary.jsonl (reports/m75_tools/summarize.py), rename-card-diff.json and memory/ops-compare.json."""
import json
import re
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
PROV = DEV / 'reports/m76-prov'
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu, memory_layout as ml, still_effects  # noqa: E402

read = lambda path: (DEV / path).read_text().replace('\r\n', '\n')
SHAPE, SHAPE_H = read('mod/x100t_shape.c'), read('mod/x100t_shape.h')
ENTRY_C, ENTRY_H = read('mod/x100t_text_entry.c'), read('mod/x100t_text_entry.h')
RECIPES, SETTINGS = read('mod/x100t_fx_recipes.c'), read('mod/x100t_fx_settings.c')

ADDED = {  # choice: computed crop of the size's 3:2 frame (x100t_shape_bounds), as recorded in the asp runs
    'L17x6': (4896, 1728), 'L2p35x1': (4896, 2080), 'L7x6': (3808, 3264),
    'M17x6': (3456, 1216), 'M2p35x1': (3456, 1472), 'M7x6': (2688, 2304),
    'S17x6': (2496, 880), 'S2p35x1': (2496, 1064), 'S7x6': (1936, 1664),
}
M75_KEPT = {'L65x24': (4896, 1808), 'L5x4': (4080, 3264), 'M65x24': (3456, 1280), 'M5x4': (2880, 2304),
            'S65x24': (2496, 920), 'S5x4': (2080, 1664)}
FRAMES = {'L': (4896, 3264), 'M': (3456, 2304), 'S': (2496, 1664)}
RATIOS = {'65x24': (65, 24), '5x4': (5, 4), '17x6': (17, 6), '2p35x1': (47, 20), '7x6': (7, 6)}


def summary(name):
    return {d['run']: d for d in map(json.loads, (PROV / name).read_text().splitlines())}


def bounds(width, height, rw, rh):
    """x100t_shape_bounds, transcribed: the centered crop aligned to 16 columns / 8 rows."""
    w, h = width, height
    if width * rh > height * rw:
        w = (height * rw * 2 // rh + 16) // 32 * 16
    else:
        h = (width * rh * 2 // rw + 8) // 16 * 8
    return min(w, width & ~15), min(h, height & ~7)


# ---------------- ratios ----------------
def test_ratio_table_appends_the_three_ratios():
    assert '#define SHAPE_RATIO_COUNT 6' in SHAPE_H
    assert '{ {0, 0}, {65, 24}, {4, 3}, {5, 4}, {17, 6}, {47, 20}, {7, 6} }' in SHAPE      # M75's 1-3 keep their values
    assert fx_menu.SIZE_RATIOS == ('65:24', '4:3', '5:4', '17:6', '2.35:1', '7:6')


def test_bounds_give_the_recorded_sizes():
    for name, size in {**ADDED, **M75_KEPT}.items():
        assert bounds(*FRAMES[name[0]], *RATIOS[name[1:]]) == size, name


def test_every_added_choice_records_its_crop_with_consistent_metadata():
    runs = summary('asp-summary.jsonl')
    for name, size in {**ADDED, **M75_KEPT}.items():
        run = runs[f'm76-a-{name}']
        jpegs = [f for f in run['files'] if f['file'].endswith('JPG')]
        assert [tuple(f['images'][0]['pixels']) for f in jpegs] == [size], name
        assert all(f['images'][0]['consistent'] for f in jpegs) and run['last_report'][1]['mismatch'] == 0, name
    persist = runs['m76-a-persist-S235']
    assert [tuple(f['images'][0]['pixels']) for f in persist['files'] if f['file'].endswith('JPG')] == [(2496, 1064)] * 3
    assert persist['last_report'][0]['ratio'] == 5


def test_every_crop_is_centered_in_its_stock_frame():
    data = json.loads((PROV / 'crops.json').read_text())
    for name, crop in data['crops'].items():
        assert (crop['top'], crop['left']) == (crop['centered_top'], crop['centered_left']), name
        assert crop['mean'] < 1 and crop['max'] <= 16, name
    for name in ('L17x6', 'L2p35x1', 'M17x6', 'M2p35x1', 'S17x6'):       # MCU-aligned row crops: identical
        assert data['crops'][f'm76-a-{name}']['identical'], name
    assert all(r['pixels_equal'] for r in data['references'].values())      # stock 3:2 unchanged since M75


# ---------------- Q ----------------
def test_q_picker_is_extended_with_the_same_keys():
    source = read('src/x100t_dev/fx_menu.py')
    assert 'SIZE_Q_NODE = 0xaa35f4' in source and 'size_q_choices(menu, text, rows)' in source
    assert "text(f\"{letter}{ratio.removesuffix(':1')}\", shooting_rows[size * 3][0]), 0" in source
    assert "ordered.append((13 + size * len(SIZE_RATIOS) + r, 0))" in source


def test_q_selections_and_persistence():
    q4 = summary('q4-summary.jsonl')
    expect = {'m76-q4-show-L6524': (1, (4896, 1808)), 'm76-q4-pick-M54': (3, (2880, 2304)),
              'm76-q4-pick-S43-left': (2, (2224, 1664)), 'm76-q4-6524-to-32': (0, (4896, 3264)),
              'm76-q4-back': (1, (4896, 1808))}
    for run, (ratio, size) in expect.items():
        assert q4[run]['last_report'][0]['ratio'] == ratio, run
        assert [tuple(f['images'][0]['pixels']) for f in q4[run]['files'] if f['file'].endswith('JPG')] == [size], run
    final = summary('final-summary.jsonl')
    assert final['m76-f-q-show-M235']['last_report'][0]['ratio'] == 5
    assert [tuple(f['images'][0]['pixels']) for f in final['m76-f-q-S235']['files'] if f['file'].endswith('JPG')] == [(2496, 1064)]


# ---------------- text entry and RENAME RECIPE ----------------
def test_text_block_layout_agrees_between_c_and_host():
    assert (0x1a00, 0x100, 'x100t_fx_text (M76 RENAME RECIPE text entry)', 'recipe management', 'boot') in ml.STATE_BLOCKS
    assert still_effects.TEXT_AT == 0x1a00 and still_effects.TEXT_WORDS == 64
    assert 'TEXT_RECIPE_SETTING = 7,\n       TEXT_RECIPE_CHILDREN,\n       TEXT_LENGTH, TEXT_DONE_LENGTH' in ENTRY_H
    assert 'TEXT_RECORD = 24, TEXT_EDIT = 32, TEXT_DONE = 48' in ENTRY_H
    assert '#define RENAME_BYTES 25' in RECIPES and fx_menu.TEXT_MAX == 24         # the page limit fits the name cache
    assert fx_menu.TEXT_CHARACTERS == 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. '
    assert '"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. "' in ENTRY_C
    assert (fx_menu.TEXT_FIRST_SETTING, fx_menu.TEXT_PAGE_SETTING, fx_menu.TEXT_RECIPE_SETTING) == (0x40c, 0x410, 0x411)


def test_text_plan_is_zero_without_the_page():
    saved = fx_menu.TABLE.pop('text', None)
    try:
        assert still_effects.text_plan(object()) == bytes(256)
    finally:
        if saved is not None:
            fx_menu.TABLE['text'] = saved


def test_rename_uses_update_transaction_and_keeps_every_other_byte():
    assert 'if (rename_active)\n        save_length = rename_serialize(count);' in RECIPES
    assert 'manage_kind = MANAGE_UPDATE;' in RECIPES[RECIPES.index('int fx_rename_request'):]
    body = RECIPES[RECIPES.index('static unsigned int rename_serialize'):RECIPES.index('static void update_read')]
    assert 'update_original[i]' in body and 'serialize_titled' not in body
    assert 'fx_text_renamed(status);' in RECIPES[RECIPES.index('static void manage_done'):]


def test_names_with_unsupported_characters_are_never_opened():
    capture = RECIPES[RECIPES.index('static void rename_capture'):RECIPES.index('static void rename_move')]
    assert 'rename_lengths[position] = -1;' in capture and capture.count('return;') >= 3
    assert "(c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '-' || c == '.' || c == ' '" in RECIPES
    assert 'refuse(OF_PAGE_ TEXT_UNSUPPORTED);' in ENTRY_C and 'refuse(OF_PAGE_ TEXT_EDGE_SPACE);' in ENTRY_C     # M87 correction (2026-12-23): the engine serves two pages; OF_PAGE_ names the one


def test_diagnostic_page_stays_out_of_the_default_build():
    # M77 correction (2026-12-11): the page is NAME RECIPE (RENAME RECIPE plus NEW RECIPE, X100T_M77_RECIPE_INTEGRATION.md)
    assert not fx_menu.TEXT_ENTRY_DIAGNOSTIC and fx_menu.TEXT_PAGE == 'NAME RECIPE'
    assert ENTRY_C.count('#ifdef X100T_TEXT_ENTRY_DIAGNOSTIC') == 1 and ENTRY_C.count('#ifndef X100T_TEXT_ENTRY_DIAGNOSTIC') == 1
    assert 'X100T_TEXT_ENTRY_DIAGNOSTIC' not in RECIPES and 'X100T_TEXT_ENTRY_DIAGNOSTIC' not in SETTINGS


def test_recorded_renames_change_only_the_name():
    diff = json.loads((PROV / 'rename-card-diff.json').read_text())
    assert diff['street']['changed'] == {'A_STREET.JSN': ['- "name": "STREET 400",', '+ "name": "STREET 800",']}
    assert diff['noname']['changed'] == {'C_NONAME.JSN': ['-{', '+{"name": "N1", ']}
    assert diff['edge']['changed'] == {'A_STREET.JSN': ['- "name": "STREET 400",', '+ "name": "A",']}
    assert diff['max']['changed'] == {'C_NONAME.JSN': ['-{', '+{"name": "' + 'W' * 24 + '", ']}
    for run in ('mixed', 'long', 'cancel'):
        assert diff[run]['changed'] == {}, run
    for run in diff.values():
        assert run['missing'] == [] and 'UPDATE.BAK' not in run['files']


# ---------------- memory ----------------
def test_size_optimized_sources_use_oz_and_photographic_code_does_not():
    source = read('src/x100t_dev/still_effects.py')
    # M78 correction (2026-12-11): the copied VIGNETTE engine (tone_fx.c) builds at -Os (X100T_M78_VIGNETTE.md)
    assert "level = ['-Oz'] if source.name in SIZE_OPTIMIZED else ['-Os'] if source.name in UPSTREAM_SIZE else []" in source
    assert "UPSTREAM_SIZE = frozenset(('tone_fx.c',))" in source
    assert "SIZE_OPTIMIZED = frozenset(('x100t_fx_recipes.c', 'x100t_fx_directory.c', 'x100t_fx_settings.c', 'x100t_fx_profiles.c'))" in source


def test_oz_recipe_operations_match_the_m75_build():
    compare = json.loads((PROV / 'memory/ops-compare.json').read_text())
    for pair, result in compare.items():
        allowed = {'s68.png', 'save0/DSCF0001.JPG'} if pair.startswith('m76-o-upd0') else set()
        assert set(result['differ']) <= allowed, pair       # UPDATE: one second later in Exif DateTime and live view
    memory = json.loads((PROV / 'memory/memory-plan-oz.json').read_text())
    assert memory['image_bytes'] == 303012 and memory['headroom'] == 327680 - 303012


# ---------------- inventory and ledger ----------------
def test_inventory_keeps_the_historical_65_and_their_classes():
    old = json.loads((DEV / 'reports/m75-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((PROV / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['total'] == 65 and [r['name'] for r in new['features']] == [r['name'] for r in old['features']]
    assert new['counts'] == old['counts'] and new['changes'] == []
    assert sorted(new['updated']) == ['ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)',
                                      'Recipes: library of up to 255 named recipes, 7 favorites on C1-C7']


def test_ledger_keeps_78_records_and_blockers_add_b17():
    ledger = json.loads((PROV / 'integration_ledger.json').read_text(encoding='utf-8'))
    assert len(ledger['records']) == 78 and ledger['changed'] == ['INV-24', 'INV-32']
    blockers = json.loads((DEV / 'X100T_BLOCKER_DATABASE.json').read_text(encoding='utf-8'))['blockers']
    # M77 correction (2026-12-11): M77 appends B-18 and B-19 after M76's seventeen, which stay in place and in order
    assert [b['id'] for b in blockers][:17] == ['B-%02d' % n for n in range(1, 18)] and blockers[0]['status'] == 'OPEN'
