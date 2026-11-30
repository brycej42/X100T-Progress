# SPDX-License-Identifier: GPL-2.0-or-later
"""FILM EFFECTS: native pages for the image-quality effects, on a sixth SHOOTING tab in stock's own menu tree (M46).

Pages and value rows are real 44-byte stock nodes cloned from MOVIE SET-UP, each page with its own menu group; the tab is
an entry in stock's tab registry. GROUPS and SINGLE are the effect settings in their stored order. Emulated RAM only.
"""
from pathlib import Path
import struct
import sys

from .film_menu import DATA, END, NODE_CHILDREN, NODE_RECORDS, NODE_SIZE, RECORD_WORDS, TEXT_FIRST, TEXT_LAST, pack

SHOOTING = 0xaadd4c
FIRST_SETTING = 0x3e0
ICONS = Path(__file__).resolve().parents[2] / 'adapted/x100t/icons'
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))   # gvff.py, read-only GVFF parser
ICON_SIZE = 40, 30
ROW_ICON = 1
TABLE = {}
# (row label, children); a child is (setting offset, label, choices). Offsets are the file's value indices.
GROUPS = (('GRAIN EFFECT', 'grain', ((0, 'ROUGHNESS', ('OFF', 'WEAK', 'STRONG')), (1, 'SIZE', ('SMALL', 'LARGE')))),
          ('HALATION EFFECT', 'halation', ((2, 'STRENGTH', ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA')), (3, 'COLOR', ('WARM', 'RED', 'NEUTRAL')),
                                           (6, 'SIZE', ('REALISTIC', 'MEDIUM', 'LARGE')))))   # ULTRA and SIZE: M47
SINGLE = ((4, 'COLOR CHROME EFFECT', ('OFF', 'WEAK', 'STRONG'), 'color-chrome'), (5, 'COLOR CHROME FX BLUE', ('OFF', 'WEAK', 'STRONG'), 'fx-blue'))
# M47 CLARITY: FujiMod's +5..-5 in the manual's order; stored 0 for 0, 1-5 for +1..+5, 6-10 for -1..-5 (x100t_fx_settings.h).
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
PAGE_GROUPS = (0x2e, 0x2f, 0x29)
# Page settings: a range of their own, clear of the effect values (0x3e0-0x3e7); the mod translates them as stock
# translates MOVIE SET-UP's 0x17d (x100t_fx_page_translate), so a page row shows no value.
PAGE_SETTINGS = (0x3f0, 0x3f1, 0x3f2)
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
NESTED_ICONS = {'GRAIN EFFECT': 'grain', 'HALATION EFFECT': 'halation'}
PAGES = (('FILM EFFECTS', 'grain', (
    ('GRAIN EFFECT', ((0, 'ROUGHNESS', ('OFF', 'WEAK', 'STRONG')), (1, 'SIZE', ('SMALL', 'LARGE')))),
    ('HALATION EFFECT', ((2, 'STRENGTH', ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA')),
                         (3, 'COLOR', ((0, 'WARM'), (2, 'NEUTRAL'), (1, 'RED'))),    # shown in this order; stored 0-2
                         (6, 'SIZE', ('REALISTIC', 'MEDIUM', 'LARGE')))),
    (4, 'COLOR CHROME EFFECT', ('OFF', 'WEAK', 'STRONG')),
    (5, 'COLOR CHROME FX BLUE', ('OFF', 'WEAK', 'STRONG')),
    (7, 'CLARITY', CLARITY))),)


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
    icons, titles, icon_keys = [], {}, {}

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
        node[0], node[2], node[7] = group, FIRST_SETTING + offset, parent
        # A choice is a label (stored as its position) or (stored value, label); children keys are the stored values.
        choices = [value if isinstance(value, tuple) else (index, value) for index, value in enumerate(values)]
        node[8] = menu.place(pack([v for key, _ in choices for v in (key, 0)] + [END, 0]))
        body = []
        for _, value in choices:
            body += [text(value, (value_record[0], value_shift(value))), text(value, value_record[1])] + value_record[2:]
        node[9] = menu.place(pack(body + [0xffffffff] * RECORD_WORDS))
        return menu.place(pack(node))

    def page(items, parent, title, icon):
        address = menu.place(bytes(NODE_SIZE))
        group, setting = next(groups), next(settings)
        titles[group] = text(title, MOVIE_TITLE_TEXT)
        icons.extend((titles[group], icon_key(icon)))
        if menu.read(GROUP_ROOTS + 4 * group, 1)[0] != 0:
            raise ValueError('menu group %#x already has a page' % group)
        pairs, rows = [], []
        for key, item in enumerate(items):
            if isinstance(item[0], int):
                offset, label, values = item
                node = value_row(offset, values, address, group)
            else:
                label, kids = item
                node = page([(o, l, v) for o, l, v in kids], address, label, NESTED_ICONS[label])
            pairs.append((key, node))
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
    TABLE['bytes'] = b''            # no popup groups: pages need no node swapping
    # STATE + 0xb00: the page groups (0-terminated), then each group's title text, for the mod's translation and titles.
    TABLE['pages'] = pack(list(PAGE_GROUPS) + [0] + [titles[g] for g in PAGE_GROUPS] + [0])
    TABLE['icons'] = pack(icons)
    new_children = menu.place(pack([v for pair in pairs for v in pair] + [END, 0]))
    new_records = menu.place(pack([v for row in rows for v in row] + terminator))
    menu.change(SHOOTING + NODE_CHILDREN, children_at, new_children, 'shooting children')
    menu.change(SHOOTING + NODE_RECORDS, records_at, new_records, 'shooting records')
    register_tab(menu, SIXTH_TAB_KEY)
    return entries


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
