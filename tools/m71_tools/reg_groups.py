# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: the X100T 1.11 still-engine register groups (X100T_M71_REGISTER_WRITERS.md). Read only.

    python reports/m71_tools/reg_groups.py OUT.json

Every BL to the descriptor copy routines 0x97dff4 (shadow -> MMIO) and 0x97e068 (the twin found next to it) is found
by reports/m71_tools/xrefs.py. For each call, the descriptor table (movw/movt r1) and its count (mov r2) are read from
the preceding instructions, and the table is decoded as 12-byte entries {u32 MMIO destination, u32 offset into the
shadow passed in r0, u16 word count, u16 pad} (the loads at 0x97e014-0x97e01c). Output: per call site, the group
function's entry (the nearest preceding push), the table, and every (destination, offset, count)."""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(DEV / 'reports'))
from x100t_dev import stock_image  # noqa: E402
from m71_tools.xrefs import xrefs  # noqa: E402

COPY = (0x97dff4, 0x97e068)


def decode_imm(img, at):
    """r1 (movw/movt) and r2 (mov imm) set in the 6 instructions before `at`."""
    r1_lo = r1_hi = r2 = None
    for a in range(at - 24, at, 4):
        w = img.u32(a)
        rd = (w >> 12) & 15
        imm16 = ((w >> 4) & 0xF000) | (w & 0xFFF)
        if (w & 0x0FF00000) == 0x03000000 and rd == 1:
            r1_lo = imm16
        elif (w & 0x0FF00000) == 0x03400000 and rd == 1:
            r1_hi = imm16
        elif (w & 0x0FEF0000) == 0x03A00000 and rd == 2:           # mov r2, #imm (rotated)
            rot = ((w >> 8) & 15) * 2
            v = w & 0xFF
            r2 = ((v >> rot) | (v << (32 - rot))) & 0xFFFFFFFF if rot else v
    if r1_lo is None or r1_hi is None:
        return None, r2
    return (r1_hi << 16) | r1_lo, r2


def entry(img, at):
    for a in range(at, at - 0x400, -4):
        w = img.u32(a)
        if (w & 0xFFFF0000) == 0xE92D0000:                           # push {...}
            return a
    return None


def main(out):
    img = stock_image.load('x100t-111')
    rows = []
    for at, kind, dest, _ in xrefs(list(COPY)):
        if kind != 'bl':
            continue
        table, count = decode_imm(img, at)
        descs = []
        if table and count and count < 512:
            for i in range(count):
                d, off, n = struct.unpack('<IIH', img.read(table + 12 * i, 10))
                descs.append([hex(d), hex(off), n])
        rows.append(dict(site=hex(at), routine=hex(dest), function=hex(entry(img, at) or 0),
                         table=hex(table) if table else None, count=count, descriptors=descs))
    Path(out).write_text(json.dumps(rows, indent=1))
    print(len(rows), 'call sites;', sum(1 for r in rows if r['table']), 'with a decoded table')


if __name__ == '__main__':
    main(sys.argv[1])
