# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 host tier: RAW CONVERSION added films (X100T_M65_RAW_CONVERSION.md). The stock words the four hooks displace
(commit 0x1074668, development 0x1d2dfbc, the 0x2d9 value case slot 0x108c7a8, the MakerNote FilmMode map's default
case 0x1d0273c), the picker's added keys on a stand-in menu, the entry assembly, and x100t_raw_tag / x100t_raw_key
compiled for the host with sanitizers from the mod source. No emulator run, no camera; the emulator evidence is the
experimental matrix (reports/m65_tools/raw_matrix.py)."""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import film_assets, fx_menu, memory_layout as ml, still_effects as se  # noqa: E402

BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/raw-host'
SOURCE = (DEV / 'mod/x100t_fx_settings.c').read_text()
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text()
FILMS = (14, 15, 16, 17, 18, 20, 21, 22, 23)
NONE = 0xffffffff


def u32(image, address):
    return struct.unpack('<I', image.read(address, 4))[0]


def test_stock_words_the_hooks_displace(x100t):
    assert u32(x100t, se.RAW_COMMIT) == se.RAW_COMMIT_WORD == 0xe92d4878          # push {r3-r6, fp, lr}
    assert u32(x100t, se.RAW_DEVELOP) == se.RAW_DEVELOP_WORD == 0xe5943008        # ldr r3, [r4, #8]
    assert u32(x100t, se.RAW_VALUE_SLOT) == se.RAW_VALUE_CASE == 0x108da38        # the 0x2d9 jump slot
    assert u32(x100t, se.RAW_TAG) == se.RAW_TAG_WORD == 0xe3e03000                # mvn r3, #0
    assert u32(x100t, se.RAW_TAG + 4) == 0xe58830d0                               # str r3, [r8, #0xd0]
    assert se.RAW_TAG_DONE == se.RAW_TAG + 8
    # the value case reads the conversion block's monochrome word first, so the entry may reuse r3
    assert u32(x100t, se.RAW_VALUE_CASE) == 0xe30f334c and u32(x100t, se.RAW_VALUE_CASE + 8) == 0xe593301c


def test_layout_block():
    blocks = {name.split(' ')[0]: (offset, size) for offset, size, name, *_ in ml.STATE_BLOCKS}
    assert blocks['x100t_fx_raw'] == (0x17a0, 0x60) and se.RAW_AT == 0x17a0
    ml.check_state_blocks()


class StandIn:
    CHILDREN, RECORDS, VALUES = 0xab0000, 0xab1000, 0xa83000
    ORDER = (0, 1, 2, 3, 4, 5, 6, 8, 7, 9, 10)       # stock's picker order of keys

    def __init__(self):
        self.memory, self.changes, self.cursor = {}, [], 0x2000000
        node = [0] * (fx_menu.NODE_SIZE // 4)
        node[2] = fx_menu.RAW_SETTING
        node[fx_menu.NODE_CHILDREN // 4], node[fx_menu.NODE_RECORDS // 4] = self.CHILDREN, self.RECORDS
        self.store(fx_menu.RAW_NODE, node)
        self.store(self.CHILDREN, [v for key in self.ORDER for v in (key, 0)] + [fx_menu.END, 0])
        rows = [[0, 0x3100 + k, 0, 0x3110 + k, 0, 0, 0, 0] for k in range(11)]
        self.store(self.RECORDS, [v for row in rows for v in row] + [0xffffffff] * fx_menu.RECORD_WORDS)
        self.store(fx_menu.VALUE_TABLES + 4 * fx_menu.RAW_SETTING, [self.VALUES])
        codes = (0, 5, 3, 8, 7, 6, 0x7ffffffe, 0x7ffffffe, 0x7ffffffe, 0x7ffffffe, 0x7ffffffe)
        self.store(self.VALUES, [v for c in codes for v in (0x7ffffffe, 0x7ffffffe, c, 0x7ffffffe)] + list(fx_menu.VALUE_ROW_END))
        self.icons = {f.value: (0x5000 + f.value, 0) for f in film_assets.load()}
        # M66 correction: the picker reads the menu's film list (card films after the built-in ones) and records each card
        # film's label texts and its card table; this stand-in has no card film.
        self.films = [(f.value, f.label) for f in film_assets.load()]
        self.card_text, self.card_tables = {}, []

    def store(self, address, words):
        for i, w in enumerate(words):
            self.memory[address + 4 * i] = w

    def read(self, address, count):
        return [self.memory.get(address + 4 * i, 0) for i in range(count)]

    def place(self, data):
        address = self.cursor
        self.store(address, list(struct.unpack(f'<{len(data) // 4}I', data)))
        self.cursor += (len(data) + 7) & ~7
        return address

    def change(self, address, old, new, label):
        self.changes.append((address, old, new, label))


def test_picker_gains_the_nine_films_after_stock():
    assert fx_menu.RAW_FILMS == FILMS and fx_menu.RAW_FIRST_KEY == 11 and fx_menu.RAW_CODE == 0x100
    menu, labels = StandIn(), []

    def text(label, role):
        labels.append((label, role))
        return 0x9000 + len(labels)
    fx_menu.raw_conversion_choices(menu, text)
    (c_at, c_old, children, _), (r_at, r_old, records, _), (v_at, v_old, values, _) = menu.changes
    assert (c_at, c_old) == (fx_menu.RAW_NODE + fx_menu.NODE_CHILDREN, StandIn.CHILDREN)
    assert (r_at, r_old) == (fx_menu.RAW_NODE + fx_menu.NODE_RECORDS, StandIn.RECORDS)
    assert (v_at, v_old) == (fx_menu.VALUE_TABLES + 4 * fx_menu.RAW_SETTING, StandIn.VALUES)
    keys = [menu.read(children + 8 * i, 1)[0] for i in range(21)]
    assert keys == list(StandIn.ORDER) + list(range(11, 20)) + [fx_menu.END]
    rows = [menu.read(records + 4 * fx_menu.RECORD_WORDS * i, fx_menu.RECORD_WORDS) for i in range(21)]
    assert rows[:11] == [menu.read(StandIn.RECORDS + 32 * i, 8) for i in range(11)]        # stock unchanged
    names = {f.value: f.label for f in film_assets.load()}
    assert [label for label, _ in labels] == [names[f] for f in FILMS]
    for i, film in enumerate(FILMS):
        assert rows[11 + i] == [0, 0x5000 + film, 0, 0x9001 + i, 0, 0, 0, 0]               # the film's icon and label
    assert rows[20] == [0xffffffff] * fx_menu.RECORD_WORDS
    table = [menu.read(values + 16 * i, 4) for i in range(21)]
    assert table[:11] == [menu.read(StandIn.VALUES + 16 * i, 4) for i in range(11)]
    assert table[11:20] == [[0x7ffffffe, 0x7ffffffe, 0x100 | f, 0x7ffffffe] for f in FILMS]
    assert table[20] == list(fx_menu.VALUE_ROW_END)
    raw = struct.unpack('<24I', fx_menu.TABLE['raw'])
    assert raw == FILMS + (0,) * 7 + (0,) * 8


def test_picker_refuses_a_changed_stock_list():
    menu = StandIn()
    menu.store(StandIn.CHILDREN, [0, 0, 1, 0, fx_menu.END, 0])
    with pytest.raises(ValueError):
        fx_menu.raw_conversion_choices(menu, lambda label, role: 0)


def test_picker_refuses_a_changed_value_table():
    menu = StandIn()
    menu.store(StandIn.VALUES, [0, 0, 0, 0])
    with pytest.raises(ValueError):
        fx_menu.raw_conversion_choices(menu, lambda label, role: 0)


def test_entries():
    develop = ENTRY.split('x100t_raw_develop_entry:')[1].split('.global')[0]
    assert 'tst r3, #0x100' not in develop
    assert re.search(r'ldr r3, \[r4, #8\]\s+lsr r3, r3, #8.*\n\s+cmp r3, #1\s+ldr r3, \[r4, #8\]\s+bne STOCK_RAW_DEVELOP_NEXT', develop)
    assert 'str r3, [r2, #0x7cc]' in develop and 'b STOCK_RAW_DEVELOP_MONO' in develop
    value = ENTRY.split('x100t_raw_value_entry:')[1].split('.global')[0]
    assert 'tst r3, #0x100' not in value and 'cmp r3, #1\n    bne STOCK_RAW_VALUE_CASE' in value.replace('\r\n', '\n')
    assert 'str r0, [fp, #-0x20]' in value and 'b STOCK_RAW_VALUE_DONE' in value
    tag = ENTRY.split('x100t_raw_tag_entry:')[1]
    assert 'mov r0, r3\n    bl x100t_raw_tag\n    mov r3, r0' in tag.replace('\r\n', '\n')
    assert 'str r3, [r8, #0xd0]\n    b STOCK_RAW_TAG_DONE' in tag.replace('\r\n', '\n')
    commit = ENTRY.split('x100t_raw_commit_entry:')[1].split('.global')[0]
    assert '.word STOCK_RAW_COMMIT_WORD' in commit and 'b STOCK_RAW_COMMIT_BACK' in commit


def test_install_checks_every_displaced_word():
    install = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert ('u32(board, RAW_COMMIT) != RAW_COMMIT_WORD or u32(board, RAW_DEVELOP) != RAW_DEVELOP_WORD or '
            'u32(board, RAW_VALUE_SLOT) != RAW_VALUE_CASE or u32(board, RAW_TAG) != RAW_TAG_WORD') in install
    assert "symbols['x100t_raw_tag_entry'] - (RAW_TAG + 8)" in install


def test_tag_scheme_matches_the_metadata_writer():
    processing = (DEV / 'mod/x100t_film_processing.c').read_text()
    assert 'return builtin(selected) ? 0xf100 + selected - FILM_FIRST : original;' in processing
    assert '#define FILM_FIRST 14' in (DEV / 'mod/x100t_film_processing.h').read_text()
    assert '#define RAW_TAG_FIRST 0xf100u' in SOURCE and '#define RAW_FILM_FIRST 14u' in SOURCE


@pytest.fixture(scope='module')
def raw_host():
    WORK.mkdir(parents=True, exist_ok=True)
    text = SOURCE.replace('\r\n', '\n')
    start = text.index('/* M65 RAW CONVERSION added films')
    end = text.index('void x100t_raw_developed(unsigned int film)')
    core = text[start:end]
    core = core.replace('extern volatile unsigned int x100t_fx_raw[24];\n', '')
    commit = core.index('int x100t_raw_commit(')
    core = core[:commit] + core[core.index('unsigned int x100t_raw_key(', commit):]      # the commit writes stock RAM
    (WORK / 'raw_core.c').write_text(core)
    exe = WORK / 'raw_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', '-Wno-unused-macros', f'-I{WORK}',
                           str(DEV / 'tests/host/raw_host.c'), '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def run(exe, films, *ops):
    done = subprocess.run([str(exe), *map(str, films), '--', *map(str, ops)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-2000:]
    return [tuple(map(int, line.split())) for line in done.stdout.splitlines()]


def test_as_shot_tag_answers_listed_films_only(raw_host):
    ops = []
    for tag in (0xf100, 0xf101, 0xf104, 0xf105, 0xf106, 0xf109, 0xf10a, 0xf119, 0xf1ff, 0xf200, 0x600, 0x0, 0xf0ff, NONE):
        ops += ['tag', tag]
    out = run(raw_host, FILMS, *ops)
    answers = [row[0] for row in out]
    # ETERNA 14 .. REALA ACE 18 answer; Neutral (19, hidden) and the card films (24+) are not listed; stock tags stay -1
    assert answers == [0x10e, 0x10f, 0x112, NONE, 0x114, 0x117, NONE, NONE, NONE, NONE, NONE, NONE, NONE, NONE]
    assert [row[2] for row in out] == [1, 2, 3, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5]      # word 21 counts answers


def test_as_shot_tag_with_an_empty_list(raw_host):
    assert run(raw_host, [], 'tag', 0xf100, 'tag', 0xf106) == [(NONE, 0, 0), (NONE, 0, 0)]


def test_key_from_code(raw_host):
    ops = []
    for code in (0x10e, 0x112, 0x114, 0x117, 0x113, 0x118, 0x0, 0x5):
        ops += ['key', code]
    out = run(raw_host, FILMS, *ops)
    assert [row[0] for row in out] == [11, 15, 16, 19, 0, 0, 0, 0]
    assert [row[1] for row in out] == [1, 2, 3, 4, 5, 6, 7, 8]                        # word 20 counts lookups
