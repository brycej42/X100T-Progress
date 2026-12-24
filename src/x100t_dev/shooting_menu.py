# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 rows after NAME RECIPE on the sixth SHOOTING tab: CUSTOM SETTINGS BKT, FILM ROLL, FRAMING STYLE and CUSTOM SETTING NAMES
(mod/x100t_shooting.h). Each is built from stock nodes as fx_menu's own pages are, and only when its switch is set, so an
image without them has fx_menu's menu unchanged. Reports: X100T_M87_CUSTOM_SETTINGS_BKT.md, X100T_M87_FILM_ROLL.md,
X100T_M87_FRAMING.md, X100T_M87_CUSTOM_PROFILE_NAMES.md. Emulated RAM only."""
import os

from .film_menu import END, NODE_SIZE, RECORD_WORDS, pack

# M87's proposed default (X100T_M87_COMPILER.md): these four are in the image unless their switch is 0. The bracket needs the
# photo record, so an image without the record leaves it out unless it is asked for by name (still_effects.py refuses that).
CUSTOM_BKT = os.environ.get('X100T_CUSTOM_BKT', '0' if os.environ.get('X100T_PHOTO_RECORD') == '0' else '1') == '1'
SLOT_NAMES = os.environ.get('X100T_SLOT_NAMES', '1') != '0'
RAW_VIGNETTE = os.environ.get('X100T_RAW_VIGNETTE', '1') != '0'     # VIGNETTE in RAW CONVERSION (X100T_M87_RAW_CONVERSION.md)
FAVORITE_GUARD = os.environ.get('X100T_FAVORITE_GUARD', '1') != '0'
# development options, off by default
FILM_ROLL = os.environ.get('X100T_FILM_ROLL') == '1'
FRAMING_STYLE = os.environ.get('X100T_FRAMING_STYLE') == '1'
OPTIONS = CUSTOM_BKT or FILM_ROLL or FRAMING_STYLE
ANY = OPTIONS or SLOT_NAMES
DEFINES = tuple(name for name, on in (('X100T_CUSTOM_BKT', CUSTOM_BKT), ('X100T_FILM_ROLL', FILM_ROLL), ('X100T_FRAMING_STYLE', FRAMING_STYLE),
                                      ('X100T_SLOT_NAMES', SLOT_NAMES), ('X100T_FAVORITE_GUARD', FAVORITE_GUARD), ('X100T_RAW_VIGNETTE', RAW_VIGNETTE)) if on)
SOURCES = (('x100t_shooting.c',) if OPTIONS else ()) + (('x100t_film_roll.c',) if FILM_ROLL else ())

# free page groups (fx_menu.SPARE_PAGE_GROUPS) and the mod's setting IDs (x100t_fx_settings.c)
BKT_GROUP, ROLL_GROUP, NAMES_GROUP = 0x0d, 0x3c, 0x1c
BKT_PAGE, BKT_ROWS, FRAMING_SETTING, ROLL_PAGE, ROLL_ROWS, ROLL_ACTION = 0x414, 0x415, 0x419, 0x41a, 0x41b, 0x420
NAMES_PAGE, NAMES_SLOT, NAMES_ROWS = 0x421, 0x422, 0x423
GROUPS = ((BKT_GROUP,) if CUSTOM_BKT else ()) + ((ROLL_GROUP,) if FILM_ROLL else ()) + ((NAMES_GROUP,) if SLOT_NAMES else ())
NAME_MAX = 15                           # x100t_shooting.h SLOT_NAME_BYTES - 1
# STATE offsets of the blocks this module fills (memory_layout.STATE_BLOCKS)
NAMES_TEXT_AT, EXTRA_ROWS_AT, SLOT_PLAN_AT, ROLL_PLAN_AT, OPTIONS_AT = 0x1b00, 0x1c00, 0x1d00, 0x1d80, 0x2cc0
EXTRA_ROWS, EXTRA_WORDS, SLOT_PLAN_WORDS = 4, 2 + RECORD_WORDS, 32
LINKS = dict(x100t_names_text=NAMES_TEXT_AT, x100t_extra_rows=EXTRA_ROWS_AT, x100t_slot_plan=SLOT_PLAN_AT,
             x100t_roll_plan=ROLL_PLAN_AT, x100t_fx_options=OPTIONS_AT)
# stock's SELECT CUSTOM SETTING and EDIT/SAVE CUSTOM SETTING lists: nodes, their records (word 1 of each is the label)
SLOT_LISTS = ((0xaa9ed0, 0xa89fa8, 0x4be), (0xaad3d8, 0xab1b08, 0x4cd))
# every photo's development (x100t_photo_developing)
DEVELOP_CALL, DEVELOP = 0x117d380, 0x116e848
# IMAGE DISP. (SET-UP's SCREEN SET-UP): its setting and its OFF choice
REVIEW_SETTING, REVIEW_OFF = 0x6, 5     # stored codes (run m87-probe-disp): 3 CONTINUOUS, 0 1.5 SEC, 1 0.5 SEC, 5 OFF

BRACKET = ('OFF', 'ON')
STYLES = ('BLACK', 'LINE', 'SEMI-TRANSPARENT', 'OFF')
SHOWN = {'SEMI-TRANSPARENT': 'SEMI'}       # the row's short form of a choice too wide for its field (as SETTING CONTROL's CUSTOM)
LENGTHS = ('36', '24', '12')
ON_OFF, OFF_ON = ('ON', 'OFF'), ('OFF', 'ON')
ACTIONS = ('START ROLL', 'FINISH ROLL', 'CANCEL ROLL')

TABLE = {}


class Pages:
    def __init__(self, menu, text, icon_key, page_record, value_record, row_template, page_template, movie_row, fill, titles, icons,
                 pairs, rows, first_key, value_shift, title_role, shooting, group_roots, guard):
        self.__dict__.update({k: v for k, v in locals().items() if k != 'self'})
        self.blank = None
        self.extra = []

    def choices(self, labels):
        """(key, list text ID, row text ID) of plain labels in their stored order."""
        return [(k, self.text(label, self.value_record[1]), self.text(SHOWN.get(label, label), (self.value_record[0], self.value_shift(SHOWN.get(label, label)))))
                for k, label in enumerate(labels)]

    def row(self, setting, choices, parent, group):
        node = list(self.row_template)
        node[0], node[2], node[7] = group, setting, parent
        node[8] = self.menu.place(pack([v for key, *_ in choices for v in (key, 0)] + [END, 0]))
        node[9] = self.menu.place(pack([v for _, listed, shown in choices for v in [shown, listed] + self.value_record[2:]] +
                                       [0xffffffff] * RECORD_WORDS))
        return self.menu.place(pack(node))

    def root(self, title, icon, group, setting, lines):
        """A page of (row label text ID, setting, choices), listed on SHOOTING MENU after the rows before it."""
        menu = self.menu
        address = menu.place(bytes(NODE_SIZE))
        if menu.read(self.group_roots + 4 * group, 1)[0] != 0:
            raise ValueError('menu group %#x already has a page' % group)
        self.titles[group] = self.text(title, self.title_role)
        self.icons.extend((self.titles[group], self.icon_key(icon)))
        children, records = [], []
        for index, (label, row_setting, choices) in enumerate(lines):
            children += [index, self.row(row_setting, choices, address, group)]
            record = list(self.page_record)
            record[0] = label
            records += record
        node = list(self.page_template)
        node[0], node[2], node[7], node[6] = group, setting, self.shooting, 0
        node[8] = menu.place(pack(children + [END, 0]))
        node[9] = menu.place(pack(records + [0xffffffff] * RECORD_WORDS))
        self.fill(address, node)
        menu.change(self.group_roots + 4 * group, 0, address, 'page group %#x root' % group, guard=self.guard)
        self.listed(title, icon, address)

    def listed(self, label, icon, address):
        pair = (self.first_key + len(self.extra), address)
        record = list(self.movie_row)
        record[0] = self.text(label, self.movie_row[0])
        record[1] = self.icon_key(icon)
        self.icons.extend(record[:2])
        self.pairs.append(pair)
        self.rows.append(record)
        self.extra += [[*pair, *record]]


def add(**given):
    """Append the switched-on rows; TABLE keeps what the mod's blocks need."""
    TABLE.clear()
    if not ANY:
        return
    page = Pages(**given)
    text, label = page.text, lambda words: page.text(words, page.page_record[0])
    slots = [text('', page.value_record[1]) for _ in range(7)]          # "C3  STREET", written by the mod (slot_labels)
    short = [text(f'C{n + 1}', (page.value_record[0], page.value_shift(f'C{n + 1}'))) for n in range(7)]
    TABLE['slots'] = slots
    if CUSTOM_BKT:
        # a frame's stored value is its slot less its default (frame n: Cn), so the list order is C1-C7 with those keys
        frame = lambda n: [((slot - n) % 7, slots[slot], short[slot]) for slot in range(7)]
        page.root('CUSTOM SETTINGS BKT', 'recipes', BKT_GROUP, BKT_PAGE,
                  [(label('BRACKET'), BKT_ROWS, page.choices(BRACKET))] +
                  [(label(f'FRAME {n + 1}'), BKT_ROWS + 1 + n, frame(n)) for n in range(3)])
    if FILM_ROLL:
        blank = text('', page.value_record[0])
        TABLE['roll_row'] = label('')
        current = page.choices(('CURRENT',)) + [(n + 1, slots[n], short[n]) for n in range(7)]
        page.root('FILM ROLL', 'grain', ROLL_GROUP, ROLL_PAGE,
                  [(TABLE['roll_row'], ROLL_ACTION, [(k, text(action, page.value_record[1]), blank) for k, action in enumerate(ACTIONS)]),
                   (label('ROLL LENGTH'), ROLL_ROWS, page.choices(LENGTHS)), (label('FILM RECIPE'), ROLL_ROWS + 1, current),
                   (label('LOCK RECIPE'), ROLL_ROWS + 2, page.choices(ON_OFF)), (label('IMAGE REVIEW'), ROLL_ROWS + 3, page.choices(OFF_ON)),
                   (label('FRAME COUNTER'), ROLL_ROWS + 4, page.choices(ON_OFF))])
    if FRAMING_STYLE:
        group = page.menu.read(page.shooting, 1)[0]
        page.listed('FRAMING STYLE', 'film-borders', page.row(FRAMING_SETTING, page.choices(STYLES), page.shooting, group))
    if SLOT_NAMES:
        names(page, slots, label)
    TABLE['extra'] = page.extra


def names(page, slots, label):
    from . import fx_menu
    text, blank = page.text, page.text('', page.value_record[0])
    row_text, list_text = label(''), text('', page.value_record[1])
    listed = lambda words: [(k, text('SPACE' if w == ' ' else w, page.value_record[1]), blank) for k, w in enumerate(words)]
    page.root('CUSTOM SETTING NAMES', 'recipes', NAMES_GROUP, NAMES_PAGE,
              [(label('SLOT'), NAMES_SLOT, [(k, slot, blank) for k, slot in enumerate(slots)]),
               (row_text, NAMES_ROWS, [(0, list_text, blank)]),
               (label('CHARACTER'), NAMES_ROWS + 1, listed(fx_menu.TEXT_CHARACTERS)),
               (label('DELETE'), NAMES_ROWS + 2, listed(fx_menu.TEXT_DELETE)),
               (label('SET'), NAMES_ROWS + 3, listed(('SET NAME',)))])
    TABLE['names'] = dict(row_text=row_text, list_text=list_text)
    for node, records, first in SLOT_LISTS:
        words = page.menu.read(node, NODE_SIZE // 4)
        if words[9] != records or [page.menu.read(records + 32 * i, 2)[1] for i in range(7)] != list(range(first, first + 7)):
            raise ValueError('the custom setting list %#x differs from stock' % node)
    TABLE['list_texts'] = [[text('', first) for _ in range(7)] for _, _, first in SLOT_LISTS]


def blocks(address):
    """{STATE offset: words} for the mod; address(text ID) is a text's address in the card plan."""
    out = {OPTIONS_AT: [0] * 16} if OPTIONS else {}
    if not ANY:
        return out
    out[EXTRA_ROWS_AT] = [w for row in TABLE['extra'] for w in row] + [0] * (EXTRA_WORDS * (EXTRA_ROWS - len(TABLE['extra'])) + 8)
    plan = [address(ident) for ident in TABLE['slots']] + [0] * (SLOT_PLAN_WORDS - 7)
    if SLOT_NAMES:
        select, change = TABLE['list_texts']
        plan[7:9] = [records for _, records, _ in SLOT_LISTS]
        plan[9:16], plan[16:23] = select, change
        plan[23:25] = [address(select[0]), address(change[0])]
        out[NAMES_TEXT_AT] = [0] * 64
        out[NAMES_TEXT_AT][0:9] = [NAMES_GROUP, address(TABLE['names']['row_text']), address(TABLE['names']['list_text']), NAME_MAX,
                                   NAMES_ROWS, 0, 0, NAMES_SLOT, 0]
        plan[25] = address(select[1]) - address(select[0])
    out[SLOT_PLAN_AT] = plan
    if FILM_ROLL:
        out[ROLL_PLAN_AT] = [address(TABLE['roll_row']), 0, 0, 0]
    return out
