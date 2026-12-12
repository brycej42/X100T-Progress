# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 RAW CONVERSION: card films in the picker and AS SHOT (X100T_M66_CARD_FILM_RAW_CONVERSION.md), and the still pass
for a conversion (X100T_M66_RAW_CONVERSION_EFFECTS.md). Host and source checks; emulator evidence is
reports/m66_tools/card_raw.py and conv_effects.py."""
import re
import struct
from pathlib import Path

import pytest

from x100t_dev import film_assets, film_menu, fx_menu

from test_m65_raw_conversion import FILMS, NONE, StandIn, raw_host, run  # noqa: F401  (module fixture reused)

DEV = Path(__file__).resolve().parents[1]
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text().replace('\r\n', '\n')
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text().replace('\r\n', '\n')
STILL = (DEV / 'mod/x100t_still_effects.c').read_text().replace('\r\n', '\n')
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text().replace('\r\n', '\n')
CARDS = {24: 'BAR NEG', 25: 'SWAPPED', 27: 'SKIPS A SLOT'}


def test_as_shot_resolves_a_valid_card_slot_only(raw_host):
    tags = [0xf10a, 0xf10b, 0xf10d, 0xf119, 0xf11a]          # slots 0, 1, 3, 15 and one past the sixteen
    ops = ['valid', 0b1011]
    for tag in tags:
        ops += ['tag', tag]
    ops += ['valid', 0]
    for tag in tags:
        ops += ['tag', tag]
    out = run(raw_host, FILMS, *ops)
    assert [row[0] for row in out] == [0x118, 0x119, 0x11b, NONE, NONE] + [NONE] * 5
    assert [row[2] for row in out] == [1, 2, 3, 3, 3] + [3] * 5          # word 21 counts answers
    assert run(raw_host, FILMS, 'valid', 1 << 15, 'tag', 0xf119)[0][0] == 0x100 | 39


def test_key_of_a_card_code(raw_host):
    out = run(raw_host, FILMS, 'valid', 0b1011, 'key', 0x118, 'key', 0x11b, 'key', 0x11a, 'valid', 0, 'key', 0x118)
    assert [row[0] for row in out] == [24, 27, 0, 0]


def test_commit_accepts_a_valid_card_key():
    commit = SETTINGS[SETTINGS.index('int x100t_raw_commit('):]
    commit = commit[:commit.index('\n}\n')]
    assert 'raw_card(key)' in commit and 'RAW_CODE | film' in commit
    card = SETTINGS[SETTINGS.index('static unsigned int raw_card('):]
    assert 'film - RAW_CARD_FIRST < RAW_CARD_SLOTS && x100t_film_card_valid >> (film - RAW_CARD_FIRST) & 1' in card[:300]


class CardStandIn(StandIn):
    def __init__(self):
        super().__init__()
        self.films += [(value, label) for value, label in CARDS.items()]
        self.icons.update({value: (0x5000 + value, 0) for value in CARDS})


def test_picker_lists_card_films_after_the_built_in_ones():
    menu, labels = CardStandIn(), []

    def text(label, role):
        labels.append((label, role))
        return 0x9000 + len(labels)
    fx_menu.raw_conversion_choices(menu, text)
    (_, _, children, _), (_, _, records, _), (_, _, values, _) = menu.changes
    # the plan lists the twenty built-in rows; the card rows are published by the mod at load (publish_rows) into the room
    # reserved after the terminator, one pair per card film, from the card table below
    keys = [menu.read(children + 8 * i, 1)[0] for i in range(24)]
    assert keys == list(StandIn.ORDER) + list(range(11, 20)) + [fx_menu.END, 0, 0, 0]
    assert [label for label, _ in labels] == [dict(menu.films)[f] for f in FILMS] + list(CARDS.values())
    table = [menu.read(values + 16 * i, 4) for i in range(fx_menu.RAW_VALUE_KEYS + 1)]
    assert [row[2] for row in table[24:28]] == [0x118, 0x119, 0x7ffffffe, 0x11b]
    assert [row[2] for row in table[20:24]] == [0x7ffffffe] * 4 and table[-1] == list(fx_menu.VALUE_ROW_END)
    # the card table: the conversion's own children and records, its rows keyed by picker key, not by film
    (tchildren, trecords, base, rows, flags), = menu.card_tables
    assert (tchildren, trecords, base, flags) == (children, records, 20, film_menu.KEYS_NOT_FILMS)
    card_rows = [menu.read(rows + 32 * i, 8) for i in range(3)]
    assert [row[1] for row in card_rows] == [0x5000 + v for v in CARDS]          # each card film's icon
    assert sorted(menu.card_text) == [24, 25, 27] and all(len(v) == 1 for v in menu.card_text.values())


def test_card_labels_fit_the_settings_code():
    # M66 finding: card films carried seven label texts while the settings code wrote six (CARD_TEXTS); the seventh was
    # cut silently. Both sides now hold eight, and the plan refuses more labels than the code writes.
    assert film_menu.CARD_TEXTS == 8 and '#define CARD_TEXTS 8' in RECIPES
    assert 'more labels than the settings code writes' in (DEV / 'src/x100t_dev/film_menu.py').read_text()


def test_conversion_pass_is_armed_once_per_development():
    develop = ENTRY.split('x100t_raw_develop_entry:')[1].split('.global')[0]
    assert develop.index('bl x100t_fx_conversion_developing') < develop.index('ldr r3, [r4, #8]')
    start = STILL[STILL.index('void x100t_fx_start('):]
    start = start[:start.index('\n}\n')]
    assert "*(unsigned int *)(request + 0xc0) == 0 && conversion.pending" in start
    assert 'conversion.pending = 0;' in start and 'conversion.armed = 1;' in start
    begin = STILL[STILL.index('void x100t_fx_begin('):]
    assert '--conversion.armed;' in begin and 'plane = *(unsigned int *)(request + 0xa8);' in begin
    assert 'pitch = width * 2u;' in begin and 'pass_film = DEVELOPED_FILM;' in begin
    assert 'width != CONVERSION_WIDTH || height != CONVERSION_HEIGHT' in begin
    assert re.search(r'if \(!converting\)\s+/\*[^*]*\*/\s+date_stamp\(', begin)
    assert 'x100t_fx_quality[Q_MODE] == 1u && !converting' in begin
    assert '#define CONVERSION_WIDTH 4896u' in STILL and '#define CONVERSION_HEIGHT 3264u' in STILL


def test_report_words_stay_inside_the_raw_block():
    assert '#define RAW_REPORT_MARKED 22u' in STILL and '#define RAW_REPORT_PASSES 23u' in STILL
    assert 'extern volatile unsigned int x100t_fx_raw[24];' in STILL


@pytest.mark.parametrize('values', [{}, {0: 2, 1: 1}, {18: 5, 19: 12}])
def test_fxsets_fixture_is_a_format_3_record(values):
    import sys
    sys.path.insert(0, str(DEV / 'reports'))
    from m66_tools.conv_effects import fxsets
    import zlib
    b = fxsets(values)
    assert len(b) == 512 and struct.unpack_from('<I', b, 0)[0] == 0x54535846 and struct.unpack_from('<I', b, 508)[0] == zlib.crc32(b[:508])
    assert struct.unpack_from('<I', b, 32 + 52 * 7)[0] == 1
    assert all(b[36 + 52 * 7 + i] == values.get(i, 0) for i in range(20))


def test_film_assets_unchanged():
    assert film_assets.CARD_FIRST == 24 and film_assets.CARD_COUNT == 16
