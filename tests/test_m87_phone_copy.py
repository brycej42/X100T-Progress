# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 B-29 (X100T_M87_WIRELESS_GEOMETRY.md): the reduced phone copy keeps the added ratios. mod/x100t_playback.c with
X100T_PHONE_COPY compiled for a 32-bit host against stock's class, size test and encoder rows; the hook sites and the
stock size table are read from the X100T 1.11 image. The received files are checked by tests/test_m87_evidence.py."""
import struct
import subprocess

import pytest

from x100t_dev import still_effects
from test_m80_playback import ADDED, BIN, DEV
from test_m81_playback import encode_rows

WORK = DEV / 'reports/phone-host'
COPY = {'65:24': (2032, 752), '4:3': (2048, 1536), '5:4': (1920, 1536), '17:6': (2048, 720), '2.35:1': (2048, 872), '7:6': (1792, 1536)}
STOCK = {(4896, 3264): (4, 1776, 1184), (4896, 2760): (5, 2048, 1152), (3264, 3264): (3, 1664, 1664), (3456, 2304): (4, 1776, 1184),
         (3456, 1944): (5, 2048, 1152), (2304, 2304): (3, 1664, 1664), (2496, 1664): (4, 1776, 1184), (2496, 1408): (5, 2048, 1152),
         (4608, 3456): (0, 2048, 1536), (6400, 1440): (1, 2048, 1536), (3000, 3264): (2, 2048, 1536)}


@pytest.fixture(scope='module')
def copy(x100t):
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'phone_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-O1', '-Wall', '-Werror', '-DX100T_PHONE_COPY',
                           str(DEV / 'tests/host/phone_host.c'), str(DEV / 'mod/x100t_playback.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]

    def ask(sizes):
        text = ''.join(f'erow {w} {h} {m} {i}\n' for w, h, m, i in encode_rows(x100t)) + ''.join(f'copy {w} {h}\n' for w, h in sizes)
        out = subprocess.run([str(exe)], input=text, capture_output=True, text=True, timeout=60)
        assert out.returncode == 0
        return [tuple(map(int, line.split())) for line in out.stdout.splitlines()]
    return ask


def test_every_added_size_gets_its_own_copy_size(copy):
    for (name, (w, h)), row in zip(ADDED.items(), copy(ADDED.values())):
        cw, ch = COPY[name.split()[1]]
        assert row[0] == 4                                    # the class whose source rectangle is the whole picture
        assert row[2:5] == (cw, ch, cw) and row[5:8] == (cw, ch, cw) and row[8:12] == (cw, ch, cw, cw), name
        assert cw <= 2048 and ch <= 1536 and cw % 16 == 0 and ch % 8 == 0
        assert cw <= w and ch <= h and row[1] == 2            # always a reduction, both ways
        assert abs(cw * h / (ch * w) - 1) < 0.005, name


def test_copy_index_is_stocks_next_larger_copy(copy, x100t):
    rows = {(w, h): i for w, h, m, i in encode_rows(x100t) if m == 1}
    for (name, _), row in zip(ADDED.items(), copy(ADDED.values())):
        cw, ch = COPY[name.split()[1]]
        assert row[12] == (rows[(1776, 1184)] if cw * ch <= 1776 * 1184 else rows[(2048, 1536)])


def test_stock_and_foreign_sizes_keep_stocks_answers(copy):
    for (size, (kind, w, h)), row in zip(STOCK.items(), copy(STOCK)):
        assert row[0] == kind and row[2:5] == (w, h, w), size
        assert row[5:12] == (0,) * 7                          # the hook writes nothing into the context for them


def test_stock_table_and_sites(x100t):
    table = struct.unpack('<14H', x100t.read(0x1e951fc, 28))
    assert list(zip(table[::2], table[1::2])) == [(2048, 1536)] * 3 + [(1664, 1664), (1776, 1184), (2048, 1152), (1776, 1184)]
    assert len(still_effects.PHONE_SITES) == 8
    for site, (target, _) in still_effects.PHONE_SITES.items():
        assert x100t.read(site, 4) == still_effects.bl(site, target), hex(site)
    # the class switch: 4 and 5 go to the whole-picture case, 1 and 2 to the 4:3 cuts (0x1d32068, table 0x1d32070)
    assert struct.unpack('<6I', x100t.read(0x1d32070, 24)) == (0x1d32134, 0x1d321ac, 0x1d3220c, 0x1d32088, 0x1d32088, 0x1d320c8)


def test_stock_would_cut_five_of_the_six_added_ratios():
    """Why B-29 happened, from stock's own rule: only an exact 4:3 is class 0 (whole picture)."""
    def kind(w, h):
        r = (w << 16) // h
        return 0 if r == 0x15555 else 1 if r > 0x15555 else 2
    assert {n: kind(*s) for n, s in ADDED.items() if n[0] == 'L'} == {'L 65:24': 1, 'L 4:3': 0, 'L 5:4': 2, 'L 17:6': 1, 'L 2.35:1': 1, 'L 7:6': 2}
    assert kind(*ADDED['S 4:3']) == 1                         # 2224 x 1664 is a little wider than 4:3
