# SPDX-License-Identifier: GPL-2.0-or-later
"""FILM EFFECTS: native pages for the image-quality effects, on a sixth SHOOTING tab in stock's own menu tree (M46).

Pages and value rows are real 44-byte stock nodes cloned from MOVIE SET-UP, each page with its own menu group; the tab is
an entry in stock's tab registry. GROUPS and SINGLE are the effect settings in their stored order. Emulated RAM only.
"""
from pathlib import Path
import os
import struct
import sys

from . import film_assets, shooting_menu
from .film_menu import DATA, END, KEYS_NOT_FILMS, NODE_CHILDREN, NODE_RECORDS, NODE_SIZE, RECORD_WORDS, TEXT_FIRST, TEXT_LAST, pack

SHOOTING = 0xaadd4c
FIRST_SETTING = 0x3e0
ICONS = Path(__file__).resolve().parents[2] / 'adapted/x100t/icons'
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))   # gvff.py, read-only GVFF parser
ICON_SIZE = 40, 30
ROW_ICON = 1
TABLE = {}
ANY_KEY = 0xffffffff        # M65: x100t_fx_mono_rows' key for every row of a page
# (row label, children); a child is (setting offset, label, choices). Offsets are the file's value indices.
GROUPS = (('GRAIN EFFECT', 'grain', ((0, 'ROUGHNESS', ('OFF', 'WEAK', 'STRONG')), (1, 'SIZE', ('SMALL', 'LARGE')))),
          ('HALATION EFFECT', 'halation', ((2, 'STRENGTH', ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA')), (3, 'COLOR', ('WARM', 'RED', 'NEUTRAL')),
                                           (6, 'SIZE', ('REALISTIC', 'MEDIUM', 'LARGE')))))   # ULTRA and SIZE: M47
SINGLE = ((4, 'COLOR CHROME EFFECT', ('OFF', 'WEAK', 'STRONG'), 'color-chrome'), (5, 'COLOR CHROME FX BLUE', ('OFF', 'WEAK', 'STRONG'), 'fx-blue'))
# M47 CLARITY: FujiMod's +5..-5 in the manual's order; stored 0 for 0, 1-5 for +1..+5, 6-10 for -1..-5 (x100t_fx_settings.h).
# M64 MONOCHROMATIC COLOR: FujiMod's -9..+9 in the manual's order (-9 first); stored as CLARITY: 0, 1-9 for +1..+9,
# 10-18 for -1..-9 (x100t_mono_color.h x100t_mono_step).
MONO_STEPS = tuple((9 - step if step < 0 else step, '%+d' % step if step else '0') for step in range(-9, 10))
CLARITY = ((5, '+5'), (4, '+4'), (3, '+3'), (2, '+2'), (1, '+1'), (0, '0'), (6, '-1'), (7, '-2'), (8, '-3'), (9, '-4'), (10, '-5'))
ROWS = tuple(child for _, _, children in GROUPS for child in children) + tuple(row[:3] for row in SINGLE)


def shooting_rows(menu):
    words = menu.read(SHOOTING, NODE_SIZE // 4)
    children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
    children = []
    for index in range(64):
        first, second = menu.read(children_at + index * 8, 2)
        if first == END:
            break
        children.append((first, second))
    records = [menu.read(records_at + index * RECORD_WORDS * 4, RECORD_WORDS) for index in range(len(children) + 1)]
    return children_at, records_at, children, records


def describe(menu):
    """Stock's shooting rows, read from the running board."""
    _, _, children, records = shooting_rows(menu)
    out = []
    for (key, node), record in zip(children, records):
        words = menu.read(node, NODE_SIZE // 4) if 0x800000 < node < 0x2000000 else []
        out.append(dict(node=hex(node), key=hex(key), setting=hex(words[2]) if words else None, kind=words[:2], record=[hex(v) for v in record]))
    return out


MOVIE_SETUP = 0xa86460          # stock's MOVIE SET-UP: a full page (menu group 0x1e) of value rows, child of SHOOTING
MOVIE_VALUE_ROW = 0xaa9aa0      # one of its value rows (setting 0xb6), with a two-entry choice list
# Stock opens a page by its menu group: the enter routine 0xf5a024 loads the page root from GROUP_ROOTS[group]
# (14 references, all in the menu manager). Each stock page has its own group; a clone keeping MOVIE SET-UP's 0x1e
# opened stock's page (run m46-pages2). New pages take group IDs whose slots are empty, inside the shooting-side cursor
# range (reset loop 0x8a0f84 covers groups 1-0x2f), and with the fewest compares in the menu code (0x2e: 1, 0x2f: 2
# bounds checks, 0x29: 4); stock's group-specific branches handle particular stock settings only (M46 menu notes).
GROUP_ROOTS = 0xb5929c
MOVIE_GROUP = 0x1e
PAGE_GROUPS = (0x2e, 0x2f, 0x29, 0x28, 0x1a, 0x19, 0x18, 0x1d)     # M55: 0x28 for LIGHT LEAKS (free root slot; fewest menu-range compares of the free groups; 0x27 is taken); M57: 0x18 for DATE STAMP; M64: 0x1d for MONOCHROMATIC COLOR (free; stock's default title and screen cases, as 0x2f and 0x18)
PAGE_SLOTS = 16                 # M65: STATE + 0x1500, sixteen groups, then their titles (x100t_fx_settings.h FX_PAGE_SLOTS; M57-M64: 8)
# M65 (X100T_M65_NATIVE_MENU_ARCHITECTURE.md): the free groups still usable for a titled page. Groups below 0xa have no
# title case (the switch starts at 0xa), so 2-7 are not usable. 0x2c, 0x15 and 0xd take stock's default title case;
# 0xa and 0x1c have a stock title case of their own (replaced, as for 0x28, 0x29, 0x19 and 0x1a). Their roots are 0 in
# stock; every one has a stock screen case, which the mod replaces with 0x2e's, as for 0x19, 0x1a, 0x28 and 0x29.
SPARE_PAGE_GROUPS = (0x2c, 0x15, 0x0d, 0x0a, 0x1c)
# M65 development-only capacity build (X100T_FX_DEFINES=X100T_DIAGNOSTIC_CAPACITY; never the default): five DIAGNOSTIC
# pages on the spare groups and settings 0x410-0x414, nested one in another in place of CREATIVE EFFECTS' NEGATIVE row,
# with NEGATIVE in the last; NEGATIVE and MONOCHROMATIC COLOR move to 0x43f and 0x45e-0x45f.
DIAGNOSTIC_CAPACITY = 'X100T_DIAGNOSTIC_CAPACITY' in os.environ.get('X100T_FX_DEFINES', '').split()
DIAGNOSTIC_PAGES = 5
if DIAGNOSTIC_CAPACITY:
    PAGE_GROUPS += SPARE_PAGE_GROUPS[:DIAGNOSTIC_PAGES]
else:
    PAGE_GROUPS += SPARE_PAGE_GROUPS[:1]        # M66 SETTING CONTROL (0x2c); the capacity build keeps M65's layout
# M76 text entry (mod/x100t_text_entry.c, X100T_M76_NATIVE_KEYBOARD.md): a native page listed last on SHOOTING MENU 6,
# on the next spare group (0x15), page setting 0x410, rows NAME, CHARACTER, DELETE and SET at 0x40c-0x40f. The default
# build's page is RENAME RECIPE, with a RECIPE row (0x411) first; the development-only build
# (X100T_FX_DEFINES=X100T_TEXT_ENTRY_DIAGNOSTIC) has TEXT ENTRY instead, the engine alone. The M65 capacity build, which
# uses these groups and settings, has neither.
TEXT_ENTRY_DIAGNOSTIC = 'X100T_TEXT_ENTRY_DIAGNOSTIC' in os.environ.get('X100T_FX_DEFINES', '').split()
TEXT_ENTRY = not DIAGNOSTIC_CAPACITY
TEXT_PAGE = 'TEXT ENTRY' if TEXT_ENTRY_DIAGNOSTIC else 'NAME RECIPE'    # M77: RENAME RECIPE + naming at creation
TEXT_NEW_RECIPE = 'NEW RECIPE'         # M77: the RECIPE list's first entry: SET saves the current settings under the name
TEXT_FIRST_SETTING, TEXT_PAGE_SETTING, TEXT_RECIPE_SETTING = 0x40c, 0x410, 0x411
TEXT_MAX = 16 if TEXT_ENTRY_DIAGNOSTIC else 24         # NAME RECIPE: x100t_fx_recipes.c RENAME_BYTES - 1
TEXT_CHARACTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. '
TEXT_DELETE = ('LAST CHARACTER', 'ALL CHARACTERS')
if TEXT_ENTRY:
    PAGE_GROUPS += SPARE_PAGE_GROUPS[1:2]       # 0x15
PAGE_GROUPS += shooting_menu.GROUPS             # M87: 0x0d, 0x0a, 0x1c
# Page settings: a range of their own, clear of the effect values (0x3e0-0x3e7); the mod translates them as stock
# translates MOVIE SET-UP's 0x17d (x100t_fx_page_translate), so a page row shows no value.
PAGE_SETTINGS = (0x3f0, 0x3f1, 0x3f2, 0x3f3, 0x3f4, 0x3f5, 0x3f6, 0x3f7)     # M56: CREATIVE EFFECTS, FILM BORDERS; M57: DATE STAMP; M64: MONOCHROMATIC COLOR
if DIAGNOSTIC_CAPACITY:
    PAGE_SETTINGS += tuple(range(0x410, 0x410 + DIAGNOSTIC_PAGES))
else:
    PAGE_SETTINGS += (0x401,)                   # M66 SETTING CONTROL's page row
    if TEXT_ENTRY:
        PAGE_SETTINGS += (TEXT_PAGE_SETTING,)
# Right-aligned values: each value text's own metric x (read by 0x1c78a54 for stock's halign 4) moves so its rendered
# right edge lands on stock's page value edge. Rendered edges are measured (fx_value_extents.json), not counted.
VALUE_EXTENTS = Path(__file__).with_name('fx_value_extents.json')


# Metric x is in the 640-wide layout; the panel is 720 wide. Measured (run m46-arch11): layout shifts of 79, 60, 59, 40
# and 20 moved values by 88, 67, 66, 45 and 22 screen pixels, each floor(shift * 9 / 8).
LAYOUT_TO_SCREEN = 9 / 8


def value_shift(label):
    """Layout units that move the value's rendered right edge onto stock's page value edge."""
    import json
    extents = json.loads(VALUE_EXTENTS.read_text())
    if label in extents['unmeasured']:
        return 0            # drawn unshifted once so its rendered edge can be measured; a test requires none left
    screen = extents['stock_value_edge'] - extents['right_edges'][label]
    import math
    candidates = range(min(0, screen) - 2, max(0, screen) + 2)   # negative for a value wider than the field (M47)
    return min(candidates, key=lambda units: (abs(math.floor(units * LAYOUT_TO_SCREEN) - screen), abs(units)))
# Page titles: stock draws a page's title in a switch on its group (0x19eddf0, cases from 0xa), each case calling the
# title drawer 0x19e2a8c with a title text whose bitmap starts with the page's icon. Our groups' cases go to the mod,
# which calls the same drawer with our title text; its one grid draw goes through the row-icon drawer, so the title's
# icon is drawn as on our rows. Title texts take MOVIE SET-UP's title metrics (text 0x705).
MOVIE_TITLE_TEXT = 0x705
NESTED_ICONS = {'GRAIN EFFECT': 'grain', 'HALATION EFFECT': 'halation', 'LIGHT LEAKS': 'light-leaks', 'FILM BORDERS': 'film-borders',
                'DATE STAMP': 'date-stamp', 'MONOCHROMATIC COLOR': 'mono-color', 'SETTING CONTROL': 'recipes'}
# M66 SETTING CONTROL (X100T_M66_RECIPE_SETTING_CONTROL.md; FujiMod's EDIT/SAVE CUSTOM SETTING > SETTING CONTROL): a
# nested page at the end of CREATIVE EFFECTS, one row per setting group in the manual's order (D RANGE PRIORITY has no
# X100T setting of the mod's). Values 24-31 are settings 0x402-0x409; 0 FROM CUSTOM SETTING (default), 1 GLOBAL.
POLICY_FIRST, POLICY_FIRST_SETTING = 24, 0x402
POLICY_GROUPS = ('GRAIN EFFECT', 'COLOR CHROME', 'HALATION', 'CLARITY', 'LIGHT LEAKS', 'FILM BORDERS', 'NEGATIVE', 'DATE STAMP')
# The list shows the manual's wording; the page row shows CUSTOM for FROM CUSTOM SETTING, which is wider than a page
# row's value field (run m66-c-page, drive-09: clipped at the panel edge unshifted; right-aligned it would cover the label).
POLICY_VALUES = ((0, 'FROM CUSTOM SETTING', 'CUSTOM'), (1, 'GLOBAL'))
SETTING_CONTROL = ('SETTING CONTROL', tuple((POLICY_FIRST + g, label, POLICY_VALUES) for g, label in enumerate(POLICY_GROUPS)))
# M56 CREATIVE EFFECTS: SHOOTING MENU 6's seventh row (after DELETE RECIPE), a page of creative effects; FILM BORDERS is
# its first (FujiMod's rows and values; values 11-12 are settings 0x3fb-0x3fc).
CREATIVE = ('CREATIVE EFFECTS', 'film-borders', (
    ('FILM BORDERS', ((11, 'BORDERS', ('OFF', 'ON')),
                      (12, 'STYLE', ('35MM NEGATIVE', '35MM SLIDE', 'INSTANT', 'THIN BLACK', '35-TO-120')))),
    # M58 NEGATIVE: its own row after FILM BORDERS, as FujiMod places it; value 17 is setting 0x3fd.
    (17, 'NEGATIVE', ('OFF', 'ON')),
    # M57 DATE STAMP (FujiMod's rows and values); values 13-16 are settings 0x3ec-0x3ef.
    ('DATE STAMP', ((13, 'STAMP', ('OFF', 'ON')), (14, 'STYLE', ('ORANGE LED', 'WHITE', 'YELLOW')),
                    (15, 'FORMAT', ("'YY MM DD", "DD MM 'YY", "MM DD 'YY", 'TIME')),
                    (16, 'CORNER', ('BOTTOM RIGHT', 'BOTTOM LEFT')))),
    # M64 MONOCHROMATIC COLOR (FujiMod's rows and range); values 18-19 are settings 0x3fe-0x3ff.
    ('MONOCHROMATIC COLOR', ((18, 'WARM-COOL', MONO_STEPS), (19, 'MAGENTA-GREEN', MONO_STEPS))),))
if not DIAGNOSTIC_CAPACITY:
    CREATIVE = CREATIVE[:2] + (CREATIVE[2] + (SETTING_CONTROL,),)
# M79 VIGNETTE (FujiMod's grades; X100T_M79_NATIVE_VIGNETTE.md): CREATIVE EFFECTS' last row. FujiMod lists it on its FILM
# EFFECTS page, but ours is full (seven rows, one screen: test_m48), and the last row moves no earlier row. Value 22 is
# setting 0x412 (0x45d in the capacity build).
VIGNETTE_ROW = (22, 'VIGNETTE', ('OFF', 'WEAK', 'MEDIUM', 'STRONG'))
CREATIVE = CREATIVE[:2] + (CREATIVE[2] + (VIGNETTE_ROW,),)
# M82 SMOOTH SKIN EFFECT (FujiMod's label and levels; X100T_M82_SMOOTH_SKIN.md): CREATIVE EFFECTS' seventh row, after
# VIGNETTE, so no earlier row moves; the page shows six rows, so it is alone on the second screen (run m82-k-ui). Value
# 23 is setting 0x413 (0x45c in the capacity build).
SKIN_ROW = (23, 'SMOOTH SKIN EFFECT', ('OFF', 'WEAK', 'STRONG'))
CREATIVE = CREATIVE[:2] + (CREATIVE[2] + (SKIN_ROW,),)
if DIAGNOSTIC_CAPACITY:
    def diagnostic_chain(level, leaf):
        label = f'DIAGNOSTIC {level}'
        NESTED_ICONS[label] = 'mono-color'          # one shared bitmap: an icon pair per row, no new resource
        return (label, (leaf,) if level == DIAGNOSTIC_PAGES else (diagnostic_chain(level + 1, leaf),))
    _items = list(CREATIVE[2])
    _items[1] = diagnostic_chain(1, _items[1])      # NEGATIVE's row opens the chain; NEGATIVE is in DIAGNOSTIC 5
    CREATIVE = CREATIVE[:2] + (tuple(_items),)
PAGES = (('FILM EFFECTS', 'grain', (
    ('GRAIN EFFECT', ((0, 'ROUGHNESS', ('OFF', 'WEAK', 'STRONG')), (1, 'SIZE', ('SMALL', 'LARGE')))),
    ('HALATION EFFECT', ((2, 'STRENGTH', ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA')),
                         (3, 'COLOR', ((0, 'WARM'), (2, 'NEUTRAL'), (1, 'RED'))),    # shown in this order; stored 0-2
                         (6, 'SIZE', ('REALISTIC', 'MEDIUM', 'LARGE')))),
    (4, 'COLOR CHROME EFFECT', ('OFF', 'WEAK', 'STRONG')),
    (5, 'COLOR CHROME FX BLUE', ('OFF', 'WEAK', 'STRONG')),
    (7, 'CLARITY', CLARITY),
    # M55 LIGHT LEAKS (FujiMod's rows and values); values 8-10 are settings 0x3f8-0x3fa (setting_of)
    ('LIGHT LEAKS', ((8, 'LEAKS', ('OFF', 'SUBTLE', 'STRONG')), (9, 'COLOR', ('WARM', 'RED', 'RAINBOW')),
                     (10, 'EXPIRED', ('OFF', 'ON')))))),)
LEAKS_FIRST_SETTING = 0x3f8


# M57: the stock setting ID of each effect value index, as x100t_fx_settings.c's x100t_fx_setting_slots maps them back
# (a test compares the two): 0-7 at 0x3e0, LIGHT LEAKS and FILM BORDERS (8-12) at 0x3f8, DATE STAMP (13-16) at 0x3ec,
# NEGATIVE (17, M58) at 0x3fd, MONOCHROMATIC COLOR (18-19, M64) at 0x3fe-0x3ff.
SETTING_IDS = (tuple(range(0x3e0, 0x3e8)) + tuple(range(LEAKS_FIRST_SETTING, LEAKS_FIRST_SETTING + 5)) + tuple(range(0x3ec, 0x3f0)) +
               ((0x43f, 0x45e, 0x45f) if DIAGNOSTIC_CAPACITY else (0x3fd, 0x3fe, 0x3ff)))
# M79 VIGNETTE: value 22 (after the M72 half steps, which have no setting of their own) at the next free ID after RENAME
# RECIPE's rows; the capacity build, whose pages use 0x410-0x414, puts it at 0x45d.
VIGNETTE_VALUE = 22
VIGNETTE_SETTING = 0x45d if DIAGNOSTIC_CAPACITY else 0x412
SKIN_VALUE = 23                                         # M82 SMOOTH SKIN EFFECT
SKIN_SETTING = 0x45c if DIAGNOSTIC_CAPACITY else 0x413


def setting_of(offset):
    """The stock setting ID of an effect value index (x100t_fx_settings.h fx_setting_index), or of a SETTING CONTROL
    policy (M66: values 24-31 at 0x402-0x409)."""
    if offset >= POLICY_FIRST:
        return POLICY_FIRST_SETTING + offset - POLICY_FIRST
    if offset == VIGNETTE_VALUE:
        return VIGNETTE_SETTING
    if offset == SKIN_VALUE:
        return SKIN_SETTING
    return SETTING_IDS[offset]


# M48: rows that act rather than hold a value, after a page's items. FILM EFFECTS RESET returns the effects to their
# defaults through stock's shooting-menu confirmation (X100T_M48_EXTENDED_SETTINGS.md).
STOCK_RESET = 0xab0918          # SET-UP RESET: setting 0x56, group 0x42, two choices (SHOOTING MENU RESET, SET-UP RESET)
RESET_SETTING = 0x56
RESET_CHOICE = 'FILM EFFECTS RESET'
PAGE_ACTIONS = {'FILM EFFECTS': ('RESET',)}
# M49 RECIPES (X100T_M49_NATIVE_RECIPES.md): a choice row after FILM EFFECTS on the sixth SHOOTING tab. Its choices are
# the card's FUJIMOD/RECIPES/*.JSN files that this body can apply in full, LIBRARY_MAX at most, in file-name order;
# the mod writes their names into the reserved texts below and publishes one child per loaded recipe. Choosing one
# with OK applies it; the row has no value of its own. With no loadable recipe the row is not listed.
RECIPES_LABEL, RECIPES_ICON = 'RECIPES', 'recipes'
RECIPE_SETTING = FIRST_SETTING + 8     # 0x3e8: after the eight effect values; read as 0, writes ignored (mod entries)
LIBRARY_MAX = 32
LIBRARY_LABEL_CHARS = 27               # glyphs a reserved text holds before its terminator (56 bytes)
# M50 SAVE CURRENT SETTINGS (X100T_M50_NATIVE_RECIPE_MANAGEMENT.md): an action row after RECIPES, built as FILM EFFECTS
# RESET is (a SET-UP RESET clone opening stock's shooting confirmation). OK saves the live settings as a new recipe
# file; the confirmation's note is a reserved text the mod writes with the file it will create.
SAVE_LABEL, SAVE_CHOICE = 'SAVE CURRENT SETTINGS', 'SAVE AS NEW RECIPE'
SAVE_TEXTS = {0x535: 'SAVE CURRENT SETTINGS', **{0x536 + slot: 'SAVE AS A NEW RECIPE OK?' for slot in range(7)}}
SAVE_NOTE_TEXT = 0x53d
# M50 FAVORITE RECIPES: an action row after SAVE CURRENT SETTINGS with seven choices, C1-C7, each labelled by the mod with
# the recipe that slot recalls. OK opens the confirmation; its question and note are reserved texts the mod writes.
FAVORITES_LABEL, FAVORITE_SLOTS = 'FAVORITE RECIPES', 7
FAVORITE_TITLE, FAVORITE_QUESTION_TEXT = 'FAVORITE RECIPES', 0x536
# Its own setting: stock resolves a popup's records by (group, setting), so a second 0x56 clone in the SHOOTING group
# showed SAVE's records (run m50-probe2). 0x3e9 reads as 0 and ignores writes, as RECIPES' 0x3e8 does.
FAVORITE_SETTING = FIRST_SETTING + 9
# M53 DUPLICATE RECIPE and DELETE RECIPE (X100T_M53_NATIVE_RECIPE_EDITOR.md): action rows after FAVORITE RECIPES, built
# as it is (a SET-UP RESET clone), with LIBRARY_MAX choices whose labels are the RECIPES list's own texts, so they always
# name the library's rows; the mod lists them only while the library holds a recipe. Each has its own setting (stock
# resolves a popup's records by group and setting) and its own confirmation texts.
MANAGE_ROWS = (('DUPLICATE RECIPE', 'DUPLICATE RECIPE OK?', FIRST_SETTING + 10),
               ('DELETE RECIPE', 'DELETE RECIPE OK?', FIRST_SETTING + 11))
# M64 UPDATE RECIPE (X100T_M64_RECIPE_UPDATE.md): a third action row after DELETE RECIPE. The 32 IDs from 0x3e0 are all
# used (MONOCHROMATIC COLOR took 0x3fe-0x3ff), so it takes 0x400, the first ID of the mod's widened span (48 IDs).
UPDATE_SETTING = FIRST_SETTING + 32
MANAGE_ROWS += (('UPDATE RECIPE', 'UPDATE RECIPE OK?', UPDATE_SETTING),)
# M67 active recipe (X100T_M67_ACTIVE_RECIPE.md, X100T_M67_RECIPE_COMPARISON.md): two more action rows built as the three
# above, listed after CREATIVE EFFECTS while the library holds a recipe (so every earlier row keeps its place). UNSELECT
# RECIPE clears the recipe RECIPES last applied; COMPARE WITH CURRENT is read-only: its question and note are written
# by the mod with the differences between the chosen recipe and the live settings, and OK changes nothing.
UNSELECT_SETTING, COMPARE_SETTING = FIRST_SETTING + 42, FIRST_SETTING + 43     # 0x40a, 0x40b
SELECT_ROWS = (('UNSELECT RECIPE', 'UNSELECT RECIPE OK?', UNSELECT_SETTING),
               ('COMPARE WITH CURRENT', '', COMPARE_SETTING))
# The shooting menu's confirmation (screen 0x435, stock's CUSTOM SETTING reset) draws its title 0x535, its question
# CUSTOM n RESET OK? as one of 0x536-0x53c (C1-C7, the current slot: 0x536 in run m48-reset-probe5, 0x538 after C3 was
# saved in m48-reset-ok) and its note 0x53d, then OK 0x53e, CANCEL 0x53f and the guide 0x540. While our RESET row is
# current, the title, every question and the note are drawn as ours, worded as stock's SHOOTING MENU RESET
# confirmation; the buttons and guide stay stock's.
RESET_QUESTION = 'RESET FILM EFFECTS OK?'
RESET_TEXTS = {0x535: 'FILM EFFECTS RESET', **{0x536 + slot: RESET_QUESTION for slot in range(7)},
               0x53d: 'RESET SETTINGS TO DEFAULT'}


def plan(menu, first_text):
    """FILM EFFECTS (M46): stock-style full pages on a sixth SHOOTING tab; stock SHOOTING 1-5 are unchanged. One row is
    appended after stock's last SHOOTING row (it lands on the sixth tab's page); each page is a node cloned from MOVIE
    SET-UP with its own group, its value rows are cloned from a MOVIE SET-UP value row, and a nested group is another
    page. Value settings are the 0x3e0+ values the mod persists. Returns the text entries."""
    children_at, records_at, children, records = shooting_rows(menu)
    terminator = records[len(children)]
    movie_row = records[[node for _, node in children].index(MOVIE_SETUP)]
    page_template = menu.read(MOVIE_SETUP, NODE_SIZE // 4)
    row_template = menu.read(MOVIE_VALUE_ROW, NODE_SIZE // 4)
    page_record = menu.read(page_template[9], RECORD_WORDS)          # a row of the MOVIE SET-UP page: label only
    value_record = menu.read(row_template[9], RECORD_WORDS)          # a value of that row's list
    entries = []
    groups, settings = iter(PAGE_GROUPS), iter(PAGE_SETTINGS)
    icons, titles, icon_keys, page_settings = [], {}, {}, {}

    def icon_key(name):
        if name not in icon_keys:
            icon_keys[name] = menu.add_bitmap((ICONS / f'{name}.gvff').read_bytes(), ICON_SIZE)
        return icon_keys[name]

    def text(label, role):
        entries.append((label, role))
        return TEXT_LAST + first_text + len(entries)

    def fill(address, words):
        index = next(i for i, (a, _) in enumerate(menu.blocks) if a == address)
        menu.blocks[index] = (address, pack(words))

    def value_row(offset, values, parent, group):
        node = list(row_template)
        node[0], node[2], node[7] = group, setting_of(offset), parent
        # A choice is a label (stored as its position), (stored value, label) or (M66) (stored value, list label, row
        # label) when the page row shows a shorter text than the list; children keys are the stored values.
        choices = [value if isinstance(value, tuple) else (index, value) for index, value in enumerate(values)]
        node[8] = menu.place(pack([v for key, *_ in choices for v in (key, 0)] + [END, 0]))
        body = []
        for _, value, *row_label in choices:
            shown = row_label[0] if row_label else value
            body += [text(shown, (value_record[0], value_shift(shown))), text(value, value_record[1])] + value_record[2:]
        node[9] = menu.place(pack(body + [0xffffffff] * RECORD_WORDS))
        return menu.place(pack(node))

    def reset_row(parent, group, choice=RESET_CHOICE):
        # M48 FILM EFFECTS RESET: a clone of stock's SET-UP RESET row (setting 0x56, an action row with no value);
        # its one choice is FILM EFFECTS RESET (child key 0), whose OK opens the shooting menu's confirmation (mod).
        node = list(menu.read(STOCK_RESET, NODE_SIZE // 4))
        stock_record = menu.read(node[9], RECORD_WORDS)
        node[0], node[7] = group, parent
        node[8] = menu.place(pack([0, 0, END, 0]))
        record = list(stock_record)
        record[1] = text(choice, stock_record[1])           # stock's choice records: word 0 is 0, word 1 the label
        node[9] = menu.place(pack(record + [0xffffffff] * RECORD_WORDS))
        return menu.place(pack(node))

    def page(items, parent, title, icon):
        address = menu.place(bytes(NODE_SIZE))
        group, setting = next(groups), next(settings)
        titles[group] = text(title, MOVIE_TITLE_TEXT)
        page_settings[title] = setting
        icons.extend((titles[group], icon_key(icon)))
        if menu.read(GROUP_ROOTS + 4 * group, 1)[0] != 0:
            free = [g for g in range(1, 0x30) if menu.read(GROUP_ROOTS + 4 * g, 1)[0] == 0]
            raise ValueError('menu group %#x already has a page; free groups 1-0x2f: %s' % (group, ', '.join(map(hex, free))))
        pairs, rows = [], []
        for key, item in enumerate(items):
            if isinstance(item[0], int):
                offset, label, values = item
                node = value_row(offset, values, address, group)
            else:
                label, kids = item
                node = page(kids, address, label, NESTED_ICONS[label])     # M65: a nested page may hold pages
            pairs.append((key, node))
            row = list(page_record)
            row[0] = text(label, page_record[0])
            rows.append(row)
        if PAGE_ACTIONS.get(title):
            ours = {}               # one text per wording, with its first stock text's metrics
            for stock_id, label in RESET_TEXTS.items():
                ours.setdefault(label, text(label, stock_id))
            pairs_out = [w for stock_id, label in RESET_TEXTS.items() for w in (stock_id, ours[label])]
            if len(pairs_out) > 20:
                raise ValueError('at most ten replaced confirmation texts')
            TABLE['reset'] = pack([0, 0, 0, 0] + pairs_out + [0] * (28 - len(pairs_out)))
        for label in PAGE_ACTIONS.get(title, ()):
            pairs.append((len(pairs), reset_row(address, group)))
            row = list(page_record)
            row[0] = text(label, page_record[0])
            rows.append(row)
        node = list(page_template)
        node[0], node[2], node[7] = group, setting, parent
        # Word 6: stock's root-level page (MOVIE SET-UP) has 0, its nested page (AF's RELEASE/FOCUS PRIORITY,
        # 0xa90908) 1. A nested page keeps 1, as stock's does.
        node[6] = 0 if parent == SHOOTING else 1
        node[8] = menu.place(pack([v for pair in pairs for v in pair] + [END, 0]))
        node[9] = menu.place(pack([v for row in rows for v in row] + [0xffffffff] * RECORD_WORDS))
        fill(address, node)
        # The slot is 0 in stock, so the write also waits for MOVIE SET-UP's own root: the table has loaded.
        menu.change(GROUP_ROOTS + 4 * group, 0, address, 'page group %#x root' % group,
                    guard=(GROUP_ROOTS + 4 * MOVIE_GROUP, MOVIE_SETUP))
        return address

    pairs, rows = list(children), [list(row) for row in records[:len(children)]]
    tail = pairs.pop(), rows.pop()
    pairs.append(tail[0])
    rows.append(tail[1])
    for index, (label, icon, items) in enumerate(PAGES):
        node = page(items, SHOOTING, label, icon)
        pairs.append((0xf0 + index, node))
        row = list(movie_row)
        row[0] = text(label, movie_row[0])
        row[ROW_ICON] = icon_key(icon)
        icons += row[:2]            # the mod draws vector row icons by (label text, icon key)
        rows.append(row)
    # M49 RECIPES: a value row cloned like the page rows' values, on the SHOOTING list (SHOOTING's own group), with
    # LIBRARY_MAX reserved choices. Children are written by the mod; records are complete for every position.
    shooting_group = menu.read(SHOOTING, 1)[0]
    library = list(row_template)
    library[0], library[2], library[7] = shooting_group, RECIPE_SETTING, SHOOTING
    library[8] = menu.place(pack([END, 0] * (LIBRARY_MAX + 1)))
    library_texts, body = [], []
    for position in range(LIBRARY_MAX):
        pair = (text('', value_record[0]), text('', value_record[1]))
        library_texts.append(pair)
        body += list(pair) + value_record[2:]
    library[9] = menu.place(pack(body + [0xffffffff] * RECORD_WORDS))
    library_node = menu.place(pack(library))
    pairs.append((0xf0 + len(PAGES), library_node))
    row = list(movie_row)
    row[0] = text(RECIPES_LABEL, movie_row[0])
    row[ROW_ICON] = icon_key(RECIPES_ICON)
    icons += row[:2]
    rows.append(row)
    TABLE['library'] = dict(node=library_node, children=library[8], records=library[9], texts=library_texts,
                            pair_index=len(pairs) - 1, pair=(0xf0 + len(PAGES), library_node), record=row)
    # M50 SAVE CURRENT SETTINGS, listed after RECIPES (the mod keeps it listed while RECIPES is not).
    save_node = reset_row(SHOOTING, shooting_group, SAVE_CHOICE)
    save_pair = (0xf0 + len(PAGES) + 1, save_node)
    pairs.append(save_pair)
    row = list(movie_row)
    row[0] = text(SAVE_LABEL, movie_row[0])
    row[ROW_ICON] = icon_key(RECIPES_ICON)
    icons += row[:2]
    rows.append(row)
    ours, save_pairs = {}, []
    for stock_id, label in SAVE_TEXTS.items():
        ours.setdefault(label, text(label, stock_id))
        save_pairs += [stock_id, ours[label]]
    note = text('', SAVE_NOTE_TEXT)
    save_pairs += [SAVE_NOTE_TEXT, note]
    TABLE['actions'] = dict(save_node=save_node, note=note, pairs=save_pairs, pair=save_pair, record=row)
    # M50 FAVORITE RECIPES: a SET-UP RESET clone with seven choices (keys 0-6, C1-C7), labels written by the mod.
    favorites = list(menu.read(STOCK_RESET, NODE_SIZE // 4))
    stock_record = menu.read(favorites[9], RECORD_WORDS)
    favorites[0], favorites[2], favorites[7] = shooting_group, FAVORITE_SETTING, SHOOTING
    favorites[8] = menu.place(pack([v for slot in range(FAVORITE_SLOTS) for v in (slot, 0)] + [END, 0]))
    labels, body = [], []
    for slot in range(FAVORITE_SLOTS):
        record = list(stock_record)
        record[1] = text('', stock_record[1])
        labels.append(record[1])
        body += record
    favorites[9] = menu.place(pack(body + [0xffffffff] * RECORD_WORDS))
    favorites_node = menu.place(pack(favorites))
    favorites_pair = (0xf0 + len(PAGES) + 2, favorites_node)
    pairs.append(favorites_pair)
    row = list(movie_row)
    row[0] = text(FAVORITES_LABEL, movie_row[0])
    row[ROW_ICON] = icon_key(RECIPES_ICON)
    icons += row[:2]
    rows.append(row)
    title = text(FAVORITE_TITLE, 0x535)
    question = text('', FAVORITE_QUESTION_TEXT)
    favorite_note = text('', SAVE_NOTE_TEXT)
    favorite_pairs = [0x535, title] + [w for slot in range(7) for w in (0x536 + slot, question)] + [SAVE_NOTE_TEXT, favorite_note]
    TABLE['actions'].update(favorites_node=favorites_node, question=question, favorite_note=favorite_note,
                            favorite_pairs=favorite_pairs, favorite_labels=labels, favorite_pair=favorites_pair, favorite_record=row)
    def manage_row(label, question_text, setting, key):
        node = list(menu.read(STOCK_RESET, NODE_SIZE // 4))
        node[0], node[2], node[7] = shooting_group, setting, SHOOTING
        children = menu.place(pack([END, 0] * (LIBRARY_MAX + 1)))
        node[8] = children
        body = []
        for position in range(LIBRARY_MAX):
            record = list(stock_record)
            record[1] = library_texts[position][1]
            body += record
        node[9] = menu.place(pack(body + [0xffffffff] * RECORD_WORDS))
        address = menu.place(pack(node))
        pair = (key, address)
        pairs.append(pair)
        row = list(movie_row)
        row[0] = text(label, movie_row[0])
        row[ROW_ICON] = icon_key(RECIPES_ICON)
        icons.extend(row[:2])
        rows.append(row)
        title, question, note = text(label, 0x535), text(question_text, FAVORITE_QUESTION_TEXT), text('', SAVE_NOTE_TEXT)
        texts = [0x535, title] + [w for slot in range(7) for w in (0x536 + slot, question)] + [SAVE_NOTE_TEXT, note]
        return dict(node=address, title=title, question=question, note=note, pairs=texts, pair=pair, record=row, children=children)

    TABLE['manage'] = []
    for label, question_text, setting in MANAGE_ROWS:
        TABLE['manage'].append(manage_row(label, question_text, setting, 0xf0 + len(PAGES) + 3 + len(TABLE['manage'])))
    # M56 CREATIVE EFFECTS: a root page like FILM EFFECTS, listed after UPDATE RECIPE on SHOOTING MENU 6 (the mod keeps
    # that place when it rewrites the list after RECIPES; M67's two rows follow it).
    label, icon, items = CREATIVE
    creative_node = page(items, SHOOTING, label, icon)
    creative_pair = (0xf0 + len(PAGES) + 3 + len(TABLE['manage']), creative_node)
    pairs.append(creative_pair)
    row = list(movie_row)
    row[0] = text(label, movie_row[0])
    row[ROW_ICON] = icon_key(icon)
    icons += row[:2]
    rows.append(row)
    TABLE['creative'] = dict(node=creative_node, pair=creative_pair, record=row)
    TABLE['select'] = []                            # M67: UNSELECT RECIPE, COMPARE WITH CURRENT, after CREATIVE EFFECTS
    for select_label, question_text, setting in SELECT_ROWS:
        TABLE['select'].append(manage_row(select_label, question_text, setting, creative_pair[0] + 1 + len(TABLE['select'])))
    if TEXT_ENTRY:
        text_entry_page(menu, text, icon_key, page_record, value_record, row_template, page_template, movie_row, fill,
                        groups, settings, titles, icons, pairs, rows, creative_pair[0] + 1 + len(TABLE['select']),
                        library_texts)
    shooting_menu.add(menu=menu, text=text, icon_key=icon_key, page_record=page_record, value_record=value_record,
                      row_template=row_template, page_template=page_template, movie_row=movie_row, fill=fill, titles=titles,
                      icons=icons, pairs=pairs, rows=rows, first_key=creative_pair[0] + 2 + len(TABLE['select']),
                      value_shift=value_shift, title_role=MOVIE_TITLE_TEXT, shooting=SHOOTING, group_roots=GROUP_ROOTS,
                      guard=(GROUP_ROOTS + 4 * MOVIE_GROUP, MOVIE_SETUP))                          # M87
    # M65 MONOCHROMATIC COLOR availability: stock asks each row's state as (page setting, row key); the mod dims
    # CREATIVE EFFECTS' MONOCHROMATIC COLOR row and every row of its page unless the live film is one it tones.
    mono_key = [item[0] for item in items].index('MONOCHROMATIC COLOR')
    TABLE['mono_rows'] = pack([page_settings[label], mono_key, page_settings['MONOCHROMATIC COLOR'], ANY_KEY, 0, 0, 0, 0])
    TABLE['bytes'] = b''            # no popup groups: pages need no node swapping
    # STATE + 0x1500 (M65; M57-M64 + 0xb00): the page groups (0-terminated), then each group's title text, for the mod's translation and titles.
    # PAGE_SLOTS group words (0 after the last), then the title texts: the mod reads titles at [PAGE_SLOTS + i] (M57: eight).
    TABLE['pages'] = pack((list(PAGE_GROUPS) + [0] * PAGE_SLOTS)[:PAGE_SLOTS] +
                          ([titles[g] for g in PAGE_GROUPS if g in titles] + [0] * PAGE_SLOTS)[:PAGE_SLOTS])
    TABLE['icons'] = pack(icons)
    new_children = menu.place(pack([v for pair in pairs for v in pair] + [END, 0]))
    new_records = menu.place(pack([v for row in rows for v in row] + terminator))
    # The mod lists the RECIPES row only while it has a recipe: it ends the children there, and the records with them.
    TABLE['library'].update(pair_at=new_children + 8 * TABLE['library']['pair_index'],
                            record_at=new_records + 4 * RECORD_WORDS * TABLE['library']['pair_index'], terminator=terminator)
    menu.change(SHOOTING + NODE_CHILDREN, children_at, new_children, 'shooting children')
    menu.change(SHOOTING + NODE_RECORDS, records_at, new_records, 'shooting records')
    register_tab(menu, SIXTH_TAB_KEY)
    quality_choices(menu, text)                     # M58 ULTRAFINE
    size_choices(menu, text)                        # M75 IMAGE SIZE ratios
    tone_choices(menu, text)                        # M72 half-step HIGHLIGHT / SHADOW TONE
    raw_conversion_choices(menu, text)              # M65 RAW CONVERSION added films
    return entries


# M58 ULTRAFINE: stock IMAGE QUALITY's picker (node 0xa9a9fc, setting 0x189; children are the stored values 0-4: FINE,
# NORMAL, FINE+RAW, NORMAL+RAW, RAW) gains FujiMod's two choices after RAW. Each record is its stock counterpart's
# (FINE, FINE+RAW: value icon and help) with its own label. Stock stores only 0-4 (x100t_fx_quality_choice).
QUALITY_NODE, QUALITY_SETTING = 0xa9a9fc, 0x189
QUALITY_CHOICES = ((5, 'ULTRAFINE', 0), (6, 'ULTRAFINE+RAW', 2))
# Stock's per-setting value table (0x8b51c0: one pointer per setting 0-0x345, rows of four words, ended by a row of
# 0xffff): the picker posts a value only when it has a row (0x1084ca0 through 0x8b5304), and apply converts through it
# (runs m58-q-clamp-trace7-10). IMAGE QUALITY's rows: value, 0x7ffffffe, JPEG quality (1 FINE, 0 NORMAL), 2 or 3.
VALUE_TABLES, VALUE_TABLE_SETTINGS = 0xb58580, 0x346
VALUE_ROW_END = [0xffff] * 4


def quality_choices(menu, text):
    words = menu.read(QUALITY_NODE, NODE_SIZE // 4)
    if words[2] != QUALITY_SETTING:
        raise ValueError('IMAGE QUALITY node setting differs')
    children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
    children = []
    for index in range(16):
        key, child = menu.read(children_at + index * 8, 2)
        if key == END:
            break
        children.append((key, child))
    if [key for key, _ in children] != [0, 1, 2, 3, 4]:
        raise ValueError('IMAGE QUALITY choices differ from stock')
    rows = [menu.read(records_at + index * RECORD_WORDS * 4, RECORD_WORDS) for index in range(len(children) + 1)]
    if rows[-1] != [0xffffffff] * RECORD_WORDS:
        raise ValueError('IMAGE QUALITY records lack their terminator')
    added = []
    for key, label, like in QUALITY_CHOICES:
        row = list(rows[like])
        row[0], row[1] = text(label, rows[like][0]), text(label, rows[like][1])
        added.append(row)
    new_children = menu.place(pack([v for pair in children for v in pair] + [v for key, _, _ in QUALITY_CHOICES for v in (key, 0)] + [END, 0]))
    new_records = menu.place(pack([v for row in rows[:-1] + added for v in row] + rows[-1]))
    menu.change(QUALITY_NODE + NODE_CHILDREN, children_at, new_children, 'IMAGE QUALITY children')
    menu.change(QUALITY_NODE + NODE_RECORDS, records_at, new_records, 'IMAGE QUALITY records')
    # each added value gets its stock counterpart's conversion row, so stock lets the picker post it
    table_slot = VALUE_TABLES + 4 * QUALITY_SETTING
    table_at = menu.read(table_slot, 1)[0]
    values = [menu.read(table_at + 16 * index, 4) for index in range(len(children) + 1)]
    if [row[0] for row in values[:-1]] != [key for key, _ in children] or values[-1] != VALUE_ROW_END:
        raise ValueError('IMAGE QUALITY value rows differ from stock')
    extended = values[:-1] + [[key] + values[like][1:] for key, _, like in QUALITY_CHOICES] + [values[-1]]
    menu.change(table_slot, table_at, menu.place(pack([v for row in extended for v in row])), 'IMAGE QUALITY value rows')


# M75 SHAPE & ASPECT (X100T_M75_XPAN_CAPTURE.md; mod/x100t_shape.c): stock IMAGE SIZE's picker (node 0xa90934, setting
# 0x184; children keys size * 4 + aspect: 1-3 L 3:2, 16:9, 1:1; 5-7 M; 9-11 S) gains each size's 65:24, 4:3 and 5:4,
# keys 13 + size * len(SIZE_RATIOS) + ratio - 1 (12 is special to stock's row state routine), listed after that size's stock choices.
# Each record is the size's 3:2 record with its own label, and each key gets the 3:2 key's value row (the table is
# indexed by key: rows 0-11, then the end row; row 12, for no child, repeats row 0).
SIZE_NODE, SIZE_SETTING = 0xa90934, 0x184
SIZE_RATIOS = ('65:24', '4:3', '5:4', '17:6', '2.35:1', '7:6')     # M76: the last three (X100T_M76_ADDITIONAL_ASPECTS.md)
SIZE_LETTERS = ('L', 'M', 'S')
SIZE_KEYS = (1, 2, 3, 5, 6, 7, 9, 10, 11)
# M76 (X100T_M76_Q_ASPECT.md): stock's Q menu has its own IMAGE SIZE picker, node 0xaa35f4 (same setting and keys, glyph
# records 0xff000a23...). M75 left it stock, so Q drew the 3:2 glyph for an added ratio and cycled only the nine stock
# choices. It gains the same nine keys in the same order; each added record is the size's 3:2 record with no glyph and a
# text label in the shooting picker's text role (as M72's Q tone labels; plan-q drew the label over the 3:2 glyph). The third node naming 0x184, 0xaa4dbc, shares
# stock's shooting tables and is left stock (no per-slot aspect is stored).
SIZE_Q_NODE = 0xaa35f4


def size_choices(menu, text):
    words = menu.read(SIZE_NODE, NODE_SIZE // 4)
    if words[2] != SIZE_SETTING:
        raise ValueError('IMAGE SIZE node setting differs')
    children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
    children = [tuple(menu.read(children_at + 8 * i, 2)) for i in range(len(SIZE_KEYS) + 1)]
    if [key for key, _ in children] != list(SIZE_KEYS) + [END]:
        raise ValueError('IMAGE SIZE choices differ from stock')
    rows = [menu.read(records_at + i * RECORD_WORDS * 4, RECORD_WORDS) for i in range(len(SIZE_KEYS) + 1)]
    if rows[-1] != [0xffffffff] * RECORD_WORDS:
        raise ValueError('IMAGE SIZE records lack their terminator')
    ordered, records = [], []
    for size, letter in enumerate(SIZE_LETTERS):
        for i in range(3):
            ordered.append(children[size * 3 + i])
            records.append(rows[size * 3 + i])
        for r, ratio in enumerate(SIZE_RATIOS):
            row = list(rows[size * 3])
            label = f'{letter} {ratio}'
            row[0], row[1] = text(label, row[0]), text(label, row[1])
            ordered.append((13 + size * len(SIZE_RATIOS) + r, 0))
            records.append(row)
    new_children = menu.place(pack([v for pair in ordered for v in pair] + [END, 0]))
    new_records = menu.place(pack([v for row in records for v in row] + rows[-1]))
    menu.change(SIZE_NODE + NODE_CHILDREN, children_at, new_children, 'IMAGE SIZE children')
    menu.change(SIZE_NODE + NODE_RECORDS, records_at, new_records, 'IMAGE SIZE records')
    size_q_choices(menu, text, rows)
    table_slot = VALUE_TABLES + 4 * SIZE_SETTING
    table_at = menu.read(table_slot, 1)[0]
    values = [menu.read(table_at + 16 * index, 4) for index in range(13)]
    if [row[0] for row in values[:12]] != [k >> 2 for k in range(12)] or values[12] != VALUE_ROW_END:
        raise ValueError('IMAGE SIZE value rows differ from stock')
    added = [values[0]] + [values[(key - 13) // len(SIZE_RATIOS) * 4 + 1] for key in range(13, 13 + 3 * len(SIZE_RATIOS))]
    menu.change(table_slot, table_at, menu.place(pack([v for row in values[:12] + added + [values[12]] for v in row])),
                'IMAGE SIZE value rows')



def text_entry_page(menu, text, icon_key, page_record, value_record, row_template, page_template, movie_row, fill,
                    groups, settings, titles, icons, pairs, rows, key, library_texts):
    """M76 text-entry page: a root page like CREATIVE EFFECTS whose value rows are cloned from MOVIE SET-UP's. NAME's
    row label and its one list entry are reserved texts the mod rewrites with the edited text; CHARACTER lists stock's
    keyboard characters; DELETE and SET their actions. NAME RECIPE adds RECIPE first, whose list is NEW RECIPE (M77) and
    then the library's rows (the mod writes its children, as UPDATE RECIPE's). No row shows a value. Records x100t_fx_text's plan in
    TABLE['text']."""
    address = menu.place(bytes(NODE_SIZE))
    group, setting = next(groups), next(settings)
    if (group, setting) != (SPARE_PAGE_GROUPS[1], TEXT_PAGE_SETTING):
        raise ValueError('text-entry page group or setting differs')
    titles[group] = text(TEXT_PAGE, MOVIE_TITLE_TEXT)
    icons.extend((titles[group], icon_key(RECIPES_ICON)))
    if menu.read(GROUP_ROOTS + 4 * group, 1)[0] != 0:
        raise ValueError('menu group %#x already has a page' % group)
    blank = text('', value_record[0])
    # The text is the NAME row's own label (left aligned, room for TEXT_MAX characters); a right-aligned value is
    # placed from its measured width at build time, so a longer text ran past the arrow (m76-tv-limits, plan-text-value).
    row_text, list_text = text('', page_record[0]), text('', value_record[1])
    entry = lambda k, label: [k, 0, [blank, text(label, value_record[1])] + value_record[2:]]
    lines = []                                  # (setting, row label, children words, records)
    recipe_children = None
    if not TEXT_ENTRY_DIAGNOSTIC:
        # M77: NEW RECIPE (key 0) first, then the library's rows (keys 1..LIBRARY_MAX); the mod writes the children
        recipe_children = menu.place(pack([END, 0] * (LIBRARY_MAX + 2)))
        records = [blank, text(TEXT_NEW_RECIPE, value_record[1])] + value_record[2:]
        records += [v for position in range(LIBRARY_MAX) for v in [blank, library_texts[position][1]] + value_record[2:]]
        lines.append((TEXT_RECIPE_SETTING, text('RECIPE', page_record[0]), recipe_children, records))
    choices = {
        'NAME': [entry(0, '')[:2] + [[blank, list_text] + value_record[2:]]],
        'CHARACTER': [entry(k, 'SPACE' if c == ' ' else c) for k, c in enumerate(TEXT_CHARACTERS)],
        'DELETE': [entry(k, label) for k, label in enumerate(TEXT_DELETE)],
        'SET': [entry(0, 'SET TEXT' if TEXT_ENTRY_DIAGNOSTIC else 'SET NAME')],
    }
    for index, (label, items) in enumerate(choices.items()):
        children = menu.place(pack([v for k, z, _ in items for v in (k, z)] + [END, 0]))
        lines.append((TEXT_FIRST_SETTING + index, row_text if label == 'NAME' else text(label, page_record[0]), children,
                      [v for *_, record in items for v in record]))
    page_pairs, page_rows = [], []
    for index, (row_setting, label, children, records) in enumerate(lines):
        node = list(row_template)
        node[0], node[2], node[7], node[8] = group, row_setting, address, children
        node[9] = menu.place(pack(records + [0xffffffff] * RECORD_WORDS))
        page_pairs.append((index, menu.place(pack(node))))
        row = list(page_record)
        row[0] = label
        page_rows.append(row)
    node = list(page_template)
    node[0], node[2], node[7], node[6] = group, setting, SHOOTING, 0
    node[8] = menu.place(pack([v for pair in page_pairs for v in pair] + [END, 0]))
    node[9] = menu.place(pack([v for row in page_rows for v in row] + [0xffffffff] * RECORD_WORDS))
    fill(address, node)
    menu.change(GROUP_ROOTS + 4 * group, 0, address, 'page group %#x root' % group, guard=(GROUP_ROOTS + 4 * MOVIE_GROUP, MOVIE_SETUP))
    pair = (key, address)
    pairs.append(pair)
    row = list(movie_row)
    row[0] = text(TEXT_PAGE, movie_row[0])
    row[ROW_ICON] = icon_key(RECIPES_ICON)
    icons.extend(row[:2])
    rows.append(row)
    TABLE['text'] = dict(group=group, row_text=row_text, list_text=list_text, pair=pair, record=row,
                         recipe_setting=0 if TEXT_ENTRY_DIAGNOSTIC else TEXT_RECIPE_SETTING,
                         recipe_children=recipe_children or 0)


def size_q_choices(menu, text, shooting_rows):
    words = menu.read(SIZE_Q_NODE, NODE_SIZE // 4)
    if words[2] != SIZE_SETTING:
        raise ValueError('Q IMAGE SIZE node setting differs')
    children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
    children = [tuple(menu.read(children_at + 8 * i, 2)) for i in range(len(SIZE_KEYS) + 1)]
    if [key for key, _ in children] != list(SIZE_KEYS) + [END]:
        raise ValueError('Q IMAGE SIZE choices differ from stock')
    rows = [menu.read(records_at + i * RECORD_WORDS * 4, RECORD_WORDS) for i in range(len(SIZE_KEYS) + 1)]
    if rows[-1] != [0xffffffff] * RECORD_WORDS or any(row[0] >> 24 != 0xff for row in rows[:-1]):
        raise ValueError('Q IMAGE SIZE records differ from stock')
    ordered, records = [], []
    for size, letter in enumerate(SIZE_LETTERS):
        for i in range(3):
            ordered.append(children[size * 3 + i])
            records.append(rows[size * 3 + i])
        for r, ratio in enumerate(SIZE_RATIOS):
            row = list(rows[size * 3])
            # The 3:2 record's glyph is the whole size-and-ratio badge (run m76-q-show-L6524: drawn under the label).
            # The label is the record's first element, where the badge is drawn (plan-q3); as the second element with
            # no glyph (plan-q2) it started at the tile's middle and was clipped (m76-q2-cycle-right). The tile holds six
            # characters, so the Q label has no space ('L 65:24' lost its last digit in m76-q3-cycle-right; plan-q4), and
            # 2.35:1 is shown as 2.35 ('L2.35:1' lost its last two characters in m76-a-q-cycle; plan-rename).
            row[0], row[1] = text(f"{letter}{ratio.removesuffix(':1')}", shooting_rows[size * 3][0]), 0
            ordered.append((13 + size * len(SIZE_RATIOS) + r, 0))
            records.append(row)
    menu.change(SIZE_Q_NODE + NODE_CHILDREN, children_at, menu.place(pack([v for pair in ordered for v in pair] + [END, 0])),
                'Q IMAGE SIZE children')
    menu.change(SIZE_Q_NODE + NODE_RECORDS, records_at, menu.place(pack([v for row in records for v in row] + rows[-1])),
                'Q IMAGE SIZE records')


# M72 half-step tone (X100T_M72_HALF_STEP_TONE.md; mod/x100t_tone.c). Stock HIGHLIGHT TONE (0x1a6) and SHADOW TONE
# (0x1a7) each have three picker nodes: the shooting menu's, EDIT/SAVE CUSTOM SETTING's and the Q menu's (children keys
# 0-4 = +2..-2, the stored input). Each gains keys 5-8 (-1.5, -0.5, +0.5, +1.5) placed between their neighbors; each added
# record is its anchor's (the lower integer neighbor: keys 4, 3, 2, 1) with its own label, and each added key gets its
# anchor's value row, so stock stores the anchor and the mod keeps the half step (x100t_fx_tone_chosen).
TONE_NODES = {0x1a6: (0xa9da40, 0xa9e1a8, 0xaa3f88), 0x1a7: (0xaa8a88, 0xa8853c, 0xaa5d18)}
TONE_ORDER = (0, 8, 1, 7, 2, 6, 3, 5, 4)                    # display order, +2 first, as stock
TONE_LABELS = {5: '-1.5', 6: '-0.5', 7: '+0.5', 8: '+1.5'}
TONE_ANCHOR = {5: 4, 6: 3, 7: 2, 8: 1}
TONE_LABEL_ROLE = 0xa9da40                                   # Q records are glyphs: their added labels take this node's text roles


def tone_choices(menu, text):
    role_node = menu.read(TONE_LABEL_ROLE, NODE_SIZE // 4)
    role_row = menu.read(role_node[NODE_RECORDS // 4], RECORD_WORDS)
    for setting, nodes in TONE_NODES.items():
        for node in nodes:
            words = menu.read(node, NODE_SIZE // 4)
            if words[2] != setting:
                raise ValueError('tone node %#x setting differs' % node)
            children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
            children = [tuple(menu.read(children_at + 8 * i, 2)) for i in range(6)]
            if [key for key, _ in children] != [0, 1, 2, 3, 4, END]:
                raise ValueError('tone node %#x choices differ from stock' % node)
            rows = [menu.read(records_at + i * RECORD_WORDS * 4, RECORD_WORDS) for i in range(6)]
            if rows[-1] != [0xffffffff] * RECORD_WORDS:
                raise ValueError('tone node %#x records lack their terminator' % node)
            glyphs = rows[0][0] >> 24 == 0xff
            ordered, records = [], []
            for key in TONE_ORDER:
                if key < 5:
                    ordered.append((key, children[key][1]))
                    records.append(rows[key])
                    continue
                row = list(rows[TONE_ANCHOR[key]])
                label = TONE_LABELS[key]
                if glyphs:
                    row[1] = text(label, role_row[0])
                else:
                    row[0], row[1] = text(label, row[0]), text(label, row[1])
                ordered.append((key, 0))
                records.append(row)
            menu.change(node + NODE_CHILDREN, children_at, menu.place(pack([v for pair in ordered for v in pair] + [END, 0])),
                        'tone %#x children' % node)
            menu.change(node + NODE_RECORDS, records_at, menu.place(pack([v for row in records for v in row] + rows[-1])),
                        'tone %#x records' % node)
        table_slot = VALUE_TABLES + 4 * setting
        table_at = menu.read(table_slot, 1)[0]
        values = [menu.read(table_at + 16 * i, 4) for i in range(6)]
        if [row[0] for row in values[:-1]] != [0, 1, 2, 3, 4] or values[-1] != VALUE_ROW_END:
            raise ValueError('tone %#x value rows differ from stock' % setting)
        extended = values[:-1] + [[key] + values[TONE_ANCHOR[key]][1:] for key in (5, 6, 7, 8)] + [values[-1]]
        menu.change(table_slot, table_at, menu.place(pack([v for row in extended for v in row])), 'tone %#x value rows' % setting)


# M65 RAW CONVERSION (X100T_M65_RAW_CONVERSION.md). The conversion's FILM SIMULATION picker is node 0xaa6b58 (setting
# 0x2d9, parent RAW CONVERSION 0xab1e50 whose child key 2 it is), with eleven children keyed 0-10 by list position, not
# film value; each record is (0, list glyph, 0, label, 0, 0, 0, 0). Committing a key (0x1074668) writes the
# conversion's own film code to the parameter block 0xcbf34c (+8 color: 0, 5, 3, 8, 7, 6; +0x1c monochrome: 6-10),
# development (0x1d2dfbc) turns that code into the film value at 0x1927064, and the 0x2d9 value case (0x108da38) turns
# it back into the key. Added films take keys from 11; the mod stores RAW_CODE | film, so development processes the
# added film through the same film adapter as a capture. Runs m65-r-trace1 and -trace4 (experimental, stock).
RAW_NODE, RAW_SETTING, RAW_FIRST_KEY = 0xaa6b58, 0x2d9, 11
RAW_FILMS = (14, 15, 16, 17, 18, 20, 21, 22, 23)   # keys 11-19; hidden Neutral (19) is not offered
RAW_CODE = 0x100
# M66: card films follow on the conversion picker as on the shooting pickers. Their rows are published at each card load
# (film_menu.card_plan; x100t_fx_recipes.c publish_rows) with the card film's value as key (24-39), so value rows run to
# key 39: keys 20-23 have no child and carry no code.
RAW_VALUE_KEYS = film_assets.CARD_FIRST + film_assets.CARD_COUNT


def raw_conversion_choices(menu, text):
    words = menu.read(RAW_NODE, NODE_SIZE // 4)
    if words[2] != RAW_SETTING:
        raise ValueError('RAW CONVERSION film node setting differs')
    children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
    children = []
    for index in range(16):
        key, child = menu.read(children_at + index * 8, 2)
        if key == END:
            break
        children.append((key, child))
    if sorted(key for key, _ in children) != list(range(RAW_FIRST_KEY)):
        raise ValueError('RAW CONVERSION film choices differ from stock')
    rows = [menu.read(records_at + index * RECORD_WORDS * 4, RECORD_WORDS) for index in range(len(children) + 1)]
    if rows[-1] != [0xffffffff] * RECORD_WORDS or any(row[0] or row[2] or any(row[4:]) for row in rows[:-1]):
        raise ValueError('RAW CONVERSION film records differ from stock')
    labels = {film.value: film.label for film in film_assets.load()}
    added = []
    for value in RAW_FILMS:
        row = list(rows[0])
        row[1] = menu.icons[value][0]           # the film's picker icon, as on the shooting picker
        row[3] = text(labels[value], rows[0][3])
        added.append(row)
    card_labels = {value: label for value, label in menu.films if value >= film_assets.CARD_FIRST}
    cards = sorted(card_labels)
    card_rows = []
    for value in cards:
        row = list(rows[0])
        row[1] = menu.icons[value][0]
        row[3] = text(card_labels[value], rows[0][3])
        menu.card_text.setdefault(value, []).append(row[3])     # the load writes the card film's name here
        card_rows.append(row)
    keys = range(RAW_FIRST_KEY, RAW_FIRST_KEY + len(RAW_FILMS))
    base = len(children) + len(RAW_FILMS)
    new_children = menu.place(pack([v for pair in children for v in pair] + [v for key in keys for v in (key, 0)] + [END, 0] +
                                   [0, 0] * len(cards)))
    new_records = menu.place(pack([v for row in rows[:-1] + added for v in row] + rows[-1] + [0] * RECORD_WORDS * len(cards)))
    menu.change(RAW_NODE + NODE_CHILDREN, children_at, new_children, 'RAW CONVERSION film children')
    menu.change(RAW_NODE + NODE_RECORDS, records_at, new_records, 'RAW CONVERSION film records')
    if cards:
        menu.card_tables.append((new_children, new_records, base, menu.place(pack([v for row in card_rows for v in row])),
                                 KEYS_NOT_FILMS))
    table_slot = VALUE_TABLES + 4 * RAW_SETTING
    table_at = menu.read(table_slot, 1)[0]
    values = [menu.read(table_at + 16 * index, 4) for index in range(len(children) + 1)]
    if values[-1] != VALUE_ROW_END or any(row[0] != 0x7ffffffe for row in values[:-1]):
        raise ValueError('RAW CONVERSION film value rows differ from stock')
    code = {RAW_FIRST_KEY + i: RAW_CODE | value for i, value in enumerate(RAW_FILMS)}
    code.update({value: RAW_CODE | value for value in cards})
    extended = values[:-1] + [[0x7ffffffe, 0x7ffffffe, code.get(key, 0x7ffffffe), 0x7ffffffe]
                              for key in range(len(children), RAW_VALUE_KEYS if cards else base)] + [values[-1]]
    menu.change(table_slot, table_at, menu.place(pack([v for row in extended for v in row])), 'RAW CONVERSION film value rows')
    TABLE['raw'] = pack(list(RAW_FILMS) + [0] * (16 - len(RAW_FILMS)) + [0] * 8)


SIXTH_TAB_KEY = 0xd7            # tab registry key: only the default availability case, used by no setting-5 node (M45)
TABS = 0xa9f698                 # the tab registry: one child per menu page (shooting 0xca-0xce, playback, setup)
AVAILABILITY_KEYS = 0x10864ec   # setting 5's per-key jump table in stock's row-state function 0x10857a0 (keys 0-0xd8)
AVAILABILITY_DEFAULT = 0x1086850   # the default case: state 0 (shown) in every mode
SHOOTING_TAB_HANDLER = 0x10868a0   # SHOOTING 3-5's case: shown only in the shooting-menu state


# Tab icons (M46). Stock composes each tab icon from its digit glyphs: the numeral path of every ICO_TAB_*_REC_5
# icon is the standalone digit ICO 0x7a5 ("5") moved by (50, -42), or scaled 1.2 in the selected style. A sixth tab's
# icons are therefore the fifth tab's, with that path's geometry replaced by stock's digit "6" (0x7a6) under the same
# transform. Paints, flags and every other path stay stock's. Keys per column theme (stock's word 0x18397f0 picks the
# theme, as the drawer at 0x19ece14 does): (selected, normal) from ICO_TAB_REC2_5/BASE2_REC_5, REC1_5/BASE1_REC_5,
# REC3_5/BASE3_REC_5.
STOCK_BITMAPS = 0x2c0910            # 12-byte records (width, height, kind, data), indexed by key, through 0xbf0
STOCK_BITMAP_LIMIT = 0xbf0
DIGIT_FIVE, DIGIT_SIX = 0x7a5, 0x7a6
TAB_FIVE = ((0x1f6, 0x1ca), (0x1f1, 0x1b2), (0x1fb, 0x1df))
TAB_COLUMN_TABS = 6                 # SHOOTING tabs the column draws once the sixth is registered
FIT_TOLERANCE = 0.01


_IMAGE = []


def stock_vector(menu, key):
    """One stock catalog vector, parsed from the verified firmware image (the catalog's vectors are not yet in the
    board's memory when the menu is planned). Bytes after the paths are dropped: no path references a dash table."""
    import gvff
    from . import menu_abi, stock_image
    if not _IMAGE:
        _IMAGE.append(menu_abi.Image(stock_image.load(menu_abi.FIRMWARE).regions))
    image = _IMAGE[0]
    width_height, kind, at = (image.word(STOCK_BITMAPS + 12 * key + 4 * i) for i in range(3))
    following = [w for w in (image.word(STOCK_BITMAPS + 12 * k + 8) for k in range(STOCK_BITMAP_LIMIT + 1)) if w > at]
    end = min(following) if following else at + 0x2000
    blob = b''.join(struct.pack('<I', image.word(a)) for a in range(at, end, 4))
    vector = gvff.GVFF.parse(blob)
    if any(path.words[5] != gvff.NO_DASH for path in vector.paths):
        raise ValueError('stock vector %#x uses a dash table' % key)
    vector.tail = b''               # no dash table is referenced, so nothing after the paths is part of the icon
    return (width_height & 0xffff, width_height >> 16), kind, vector


def tab_six_icon(menu, key):
    """The fifth tab's icon at key, with its "5" replaced by stock's "6" through the fitted placement."""
    size, kind, icon = stock_vector(menu, key)
    five = stock_vector(menu, DIGIT_FIVE)[2].paths[1]
    six = stock_vector(menu, DIGIT_SIX)[2].paths[1]
    index = [i for i, path in enumerate(icon.paths) if bytes(path.segments) == bytes(five.segments)]
    if len(index) != 1:
        raise ValueError('tab icon %#x: no single numeral path' % key)
    numeral = icon.paths[index[0]]
    ax, ay, bx, by = five.coordinates[0::2], five.coordinates[1::2], numeral.coordinates[0::2], numeral.coordinates[1::2]
    sx, sy = (max(bx) - min(bx)) / (max(ax) - min(ax)), (max(by) - min(by)) / (max(ay) - min(ay))
    tx, ty = min(bx) - sx * min(ax), min(by) - sy * min(ay)
    residual = max(max(abs(sx * x + tx - X) for x, X in zip(ax, bx)), max(abs(sy * y + ty - Y) for y, Y in zip(ay, by)))
    if residual > FIT_TOLERANCE:
        raise ValueError('tab icon %#x: numeral is not the stock digit (residual %.4f)' % (key, residual))
    placed = [v for x, y in zip(six.coordinates[0::2], six.coordinates[1::2]) for v in (sx * x + tx, sy * y + ty)]
    icon.paths[index[0]] = numeral.with_geometry(six.segments, placed)
    return icon.serialize(), size, kind


def tab_column(menu):
    """Keys for the sixth tab's icons, and the column table the mod's tab draw reads (STATE + 0xae0)."""
    keys = []
    for selected, normal in TAB_FIVE:
        for key in (selected, normal):
            blob, size, kind = tab_six_icon(menu, key)
            keys.append(menu.add_bitmap(blob, size, kind))
    TABLE['tab_column'] = pack(keys + [TAB_COLUMN_TABS, 0])
    return keys


def register_tab(menu, key):
    """One more SHOOTING tab entry, after the fifth, in stock's own tab registry, with SHOOTING 3-5's availability."""
    words = menu.read(TABS, NODE_SIZE // 4)
    children_at, records_at = words[NODE_CHILDREN // 4], words[NODE_RECORDS // 4]
    pairs, rows = [], []
    for index in range(32):
        first, second = menu.read(children_at + index * 8, 2)
        if first == END:
            break
        pairs.append((first, second))
        rows.append(menu.read(records_at + index * RECORD_WORDS * 4, RECORD_WORDS))
    terminator = menu.read(records_at + len(pairs) * RECORD_WORDS * 4, RECORD_WORDS)
    last = max(i for i, (_, node) in enumerate(pairs) if node == SHOOTING)
    if any(k == key for k, _ in pairs):
        raise ValueError('tab key %#x is already registered' % key)
    pairs.insert(last + 1, (key, SHOOTING))
    rows.insert(last + 1, [0] * RECORD_WORDS)
    new_children = menu.place(pack([v for pair in pairs for v in pair] + [END, 0]))
    new_records = menu.place(pack([v for row in rows for v in row] + terminator))
    menu.change(TABS + NODE_CHILDREN, children_at, new_children, 'tab registry children')
    menu.change(TABS + NODE_RECORDS, records_at, new_records, 'tab registry records')
    # Visibility: stock's row-state switch for setting 5 (0x10857a0, per-key jump table at 0x10864ec) gives the key
    # stock's SHOOTING-tab handler (0x10868a0, used by 0xcc-0xce) instead of the default (always shown).
    # The table is in section 5, loaded after planning: the boot installer writes the word only once the slot holds
    # the default handler (power_cycle.boot_install), and never otherwise.
    menu.change(AVAILABILITY_KEYS + 4 * key, AVAILABILITY_DEFAULT, SHOOTING_TAB_HANDLER, 'tab availability')
    tab_column(menu)
