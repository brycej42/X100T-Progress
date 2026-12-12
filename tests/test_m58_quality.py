# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 host tier: ULTRAFINE (X100T_M58_JPEG_QUALITY.md). The mode functions of mod/x100t_fx_settings.c compiled for the
host, the IMAGE QUALITY picker's two added choices (fx_menu.quality_choices) on a stand-in menu, the entries and the
still pass's refusals. No emulator run, no camera."""
import struct
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu  # noqa: E402

BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/quality-host'
HOST = r"""
#include <stdio.h>
#include <stdlib.h>
#include "x100t_fx_settings.h"
volatile unsigned int x100t_fx_quality[8];
struct fx_settings_file x100t_fx_file;
static int saves;
static unsigned int jpeg_quality = 9, raw_mode = 9;   /* ui_input_settings +0x5c and +0x68 as stock's setters keep them */
void fx_settings_request_save(void) { ++saves; }
static void host_set_jpeg_quality(unsigned int v) { jpeg_quality = v; }
static void host_set_raw_mode(unsigned int v) { raw_mode = v; }
#include "quality_core.c"
/* Usage: OP... with OP = c KEY (the key switch's exit) | k KEY (translation). Prints: result mode file_word saves
 * jpeg_quality raw_mode, one line per op (result: the translated key; 99 for c). */
int main(int argc, char **argv)
{
    int i;
    for (i = 1; i + 1 < argc; i += 2) {
        unsigned int result = 99, key = strtoul(argv[i + 1], 0, 0);
        if (argv[i][0] == 'c')
            x100t_fx_quality_chosen(key);
        else
            result = x100t_fx_quality_key(key);
        printf("%u %u %u %d %u %u\n", result, x100t_fx_quality[0], x100t_fx_file.quality, saves, jpeg_quality, raw_mode);
    }
    return 0;
}
"""


@pytest.fixture(scope='module')
def quality_host():
    WORK.mkdir(parents=True, exist_ok=True)
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    start = source.index('/* M58 ULTRAFINE. The mode word')
    end = source.index('void fx_settings_changed(unsigned int index, unsigned int value)', start)
    core = source[start:end]
    # stock's setters (by address on the camera) become the host's recorders
    for name, host in (('STOCK_SET_JPEG_QUALITY 0x900cd8u', 'host_set_jpeg_quality'), ('STOCK_SET_RAW_MODE 0x900e98u', 'host_set_raw_mode')):
        assert core.count('#define ' + name) == 1
        core = core.replace('#define ' + name, '#define %s ((unsigned long long)%s)' % (name.split()[0], host))
    (WORK / 'quality_core.c').write_text(core)
    (WORK / 'quality_host.c').write_text(HOST)
    exe = WORK / 'quality_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-O1', '-Wall', '-Werror',
                           '-Wno-unused-function', f'-I{DEV / "mod"}', f'-I{WORK}', str(WORK / 'quality_host.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    return exe


def run(exe, *ops):
    done = subprocess.run([str(exe), *map(str, ops)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return [tuple(map(int, line.split())) for line in done.stdout.splitlines()]


def test_ultrafine_keys_set_the_fields_as_fine_and_turn_the_mode_on(quality_host):
    # ULTRAFINE (5): JPEG quality FINE (1), RAW mode JPEG (0); ULTRAFINE+RAW (6): FINE, RAW+JPEG (2); one save
    assert run(quality_host, 'c', 5) == [(99, 1, 1, 1, 1, 0)]
    assert run(quality_host, 'c', 6) == [(99, 1, 1, 1, 1, 2)]
    assert run(quality_host, 'c', 5, 'c', 6)[-1] == (99, 1, 1, 1, 1, 2)


def test_a_stock_key_turns_the_mode_off_and_leaves_the_fields_to_stock(quality_host):
    for stock in range(5):
        assert run(quality_host, 'c', 5, 'c', stock)[-1] == (99, 0, 0, 2, 1, 0)
    assert run(quality_host, 'c', 2) == [(99, 0, 0, 0, 9, 9)]          # no change, no save, fields untouched


def test_an_unknown_key_changes_nothing(quality_host):
    assert run(quality_host, 'c', 5, 'c', 7, 'c', 0x7ffffffe)[-1] == (99, 1, 1, 1, 1, 0)


def test_the_picker_reads_fine_as_ultrafine_only_while_the_mode_is_on(quality_host):
    assert [r[0] for r in run(quality_host, 'k', 0, 'k', 1, 'k', 2, 'k', 3, 'k', 4)] == [0, 1, 2, 3, 4]
    rows = run(quality_host, 'c', 5, 'k', 0, 'k', 1, 'k', 2, 'k', 3, 'k', 4)
    assert [r[0] for r in rows[1:]] == [5, 1, 6, 3, 4]


class StandIn:
    """IMAGE QUALITY's node, children and records as stock lays them out (node 0xa9a9fc, setting 0x189)."""
    CHILDREN, RECORDS, VALUES = 0xab0000, 0xab1000, 0xa8087c

    def __init__(self):
        self.memory, self.placed, self.changes, self.cursor = {}, [], [], 0x2000000
        node = [0] * (fx_menu.NODE_SIZE // 4)
        node[2] = fx_menu.QUALITY_SETTING
        node[fx_menu.NODE_CHILDREN // 4], node[fx_menu.NODE_RECORDS // 4] = self.CHILDREN, self.RECORDS
        self.store(fx_menu.QUALITY_NODE, node)
        self.store(self.CHILDREN, [v for key in range(5) for v in (key, 0x100 + key)] + [fx_menu.END, 0])
        rows = [[0xa00 + 2 * k, 0xa01 + 2 * k, 0, 0, 0, 0xff00038a + k, 0xc0600 + k, 0] for k in range(5)]
        self.store(self.RECORDS, [v for row in rows for v in row] + [0xffffffff] * fx_menu.RECORD_WORDS)
        self.store(fx_menu.VALUE_TABLES + 4 * fx_menu.QUALITY_SETTING, [self.VALUES])
        values = [[k, 0x7ffffffe, (1, 0, 1, 0, 1)[k], (2, 3, 2, 3, 2)[k]] for k in range(5)]   # stock's rows
        self.store(self.VALUES, [v for row in values for v in row] + [0xffff] * 4)

    def store(self, address, words):
        for i, w in enumerate(words):
            self.memory[address + 4 * i] = w

    def read(self, address, count):
        return [self.memory.get(address + 4 * i, 0) for i in range(count)]

    def place(self, data):
        address = self.cursor
        self.store(address, list(struct.unpack(f'<{len(data) // 4}I', data)))
        self.placed.append(address)
        self.cursor += (len(data) + 7) & ~7
        return address

    def change(self, address, old, new, label):
        self.changes.append((address, old, new, label))


def test_picker_gains_two_choices_after_raw():
    menu, labels = StandIn(), []

    def text(label, role):
        labels.append((label, role))
        return 0x9000 + len(labels)
    fx_menu.quality_choices(menu, text)
    (c_at, c_old, children, _), (r_at, r_old, records, _), (v_at, v_old, values, _) = menu.changes
    assert (v_at, v_old) == (fx_menu.VALUE_TABLES + 4 * fx_menu.QUALITY_SETTING, StandIn.VALUES)
    rows_v = [menu.read(values + 16 * i, 4) for i in range(8)]
    assert rows_v[:5] == [menu.read(StandIn.VALUES + 16 * i, 4) for i in range(5)]
    assert rows_v[5] == [5, 0x7ffffffe, 1, 2] and rows_v[6] == [6, 0x7ffffffe, 1, 2] and rows_v[7] == [0xffff] * 4
    assert (c_at, c_old) == (fx_menu.QUALITY_NODE + fx_menu.NODE_CHILDREN, StandIn.CHILDREN)
    assert (r_at, r_old) == (fx_menu.QUALITY_NODE + fx_menu.NODE_RECORDS, StandIn.RECORDS)
    keys = [menu.read(children + 8 * i, 1)[0] for i in range(8)]
    assert keys == [0, 1, 2, 3, 4, 5, 6, fx_menu.END]
    rows = [menu.read(records + 4 * fx_menu.RECORD_WORDS * i, fx_menu.RECORD_WORDS) for i in range(8)]
    stock = [menu.read(StandIn.RECORDS + 4 * fx_menu.RECORD_WORDS * i, fx_menu.RECORD_WORDS) for i in range(5)]
    assert rows[:5] == stock                                                # stock's five unchanged
    assert rows[5][2:] == stock[0][2:] and rows[6][2:] == stock[2][2:]      # FINE's and FINE+RAW's icon and help
    assert [label for label, _ in labels] == ['ULTRAFINE', 'ULTRAFINE', 'ULTRAFINE+RAW', 'ULTRAFINE+RAW']
    assert rows[7] == [0xffffffff] * fx_menu.RECORD_WORDS


def test_picker_refuses_changed_stock_value_rows():
    menu = StandIn()
    menu.store(StandIn.VALUES + 16 * 4, [0xffff] * 4)
    with pytest.raises(ValueError):
        fx_menu.quality_choices(menu, lambda label, role: 0)


def test_picker_refuses_a_changed_stock_list():
    menu = StandIn()
    menu.store(StandIn.CHILDREN, [0, 0, 1, 0, fx_menu.END, 0])
    with pytest.raises(ValueError):
        fx_menu.quality_choices(menu, lambda label, role: 0)


def test_entries_and_still_pass():
    entry = (DEV / 'mod/x100t_still_entry.S').read_text()
    quality = entry.split('x100t_quality_entry:')[1].split('.global')[0]
    assert 'mov r0, r5' in quality and 'bl x100t_fx_quality_chosen' in quality and 'b STOCK_QUALITY_COMPOSE' in quality
    install = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert 'QUALITY_SITE, QUALITY_COMPOSE = 0x10836ec, 0x9150a4' in install and "bl(QUALITY_SITE, QUALITY_COMPOSE)" in install
    translate = entry.split('x100t_translate_entry:')[1]
    assert 'cmp r2, r12' in translate.split('SLOT r2')[0] and 'bl x100t_fx_quality_key' in translate
    still = (DEV / 'mod/x100t_still_effects.c').read_text()
    # tables only at FINE's own scale, on the main encode, for the armed request; else counted as refused
    assert 'scale != FINE_SCALE' in still and 'encoded != RAF_PREVIEW_WIDTH' in still and '++x100t_fx_quality[Q_REFUSED]' in still
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    assert 'unsigned int quality;' in header and 'reserved_header;' not in header
