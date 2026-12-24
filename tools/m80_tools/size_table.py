# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 Track A (X100T_M80_PLAYBACK_SIZE_TABLE.md): the X100T 1.11 playback size table read from the verified stock
image (x100t_dev.stock_image), and every code reference to it.

The table is located by content, not by trusting M79's address: rows of three little-endian words (width, height,
class) running from 160 x 120 up to a (0xffffffff, 0xffffffff, 4) terminator. References are found three ways in the
code regions: literal-pool words equal to the table address (or an address inside the table), MOVW/MOVT pairs that
build it, and ADR/ADD-PC forms are reported by the disassembly around each hit.

    python reports/m80_tools/size_table.py OUT.json"""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import capstone  # noqa: E402
from x100t_dev import stock_image  # noqa: E402

TABLE = 0x1390bc0
ROW = 12
ADDED = {'L 65:24': (4896, 1808), 'L 4:3': (4352, 3264), 'L 5:4': (4080, 3264), 'L 17:6': (4896, 1728),
         'L 2.35:1': (4896, 2080), 'L 7:6': (3808, 3264), 'M 65:24': (3456, 1280), 'M 4:3': (3072, 2304),
         'M 5:4': (2880, 2304), 'M 17:6': (3456, 1216), 'M 2.35:1': (3456, 1472), 'M 7:6': (2688, 2304),
         'S 65:24': (2496, 920), 'S 4:3': (2224, 1664), 'S 5:4': (2080, 1664), 'S 17:6': (2496, 880),
         'S 2.35:1': (2496, 1064), 'S 7:6': (1936, 1664)}
STOCK = {'L 3:2': (4896, 3264), 'L 16:9': (4896, 2760), 'L 1:1': (3264, 3264), 'M 3:2': (3456, 2304),
         'M 16:9': (3456, 1944), 'M 1:1': (2304, 2304), 'S 3:2': (2496, 1664), 'S 16:9': (2496, 1408),
         'S 1:1': (1664, 1664)}


def rows(img):
    out, a = [], TABLE
    while True:
        w, h, c = struct.unpack('<3I', img.read(a, ROW))
        out.append((a, w, h, c))
        if w == 0xffffffff:
            return out
        a += ROW


def movw_movt(word):
    """(MOVW low16 imm, MOVT high16 imm, Rd) decoded from an ARM-state instruction word, or None."""
    if word & 0x0ff00000 == 0x03000000:
        return 'movw', ((word >> 4) & 0xf000) | (word & 0xfff), (word >> 12) & 15
    if word & 0x0ff00000 == 0x03400000:
        return 'movt', ((word >> 4) & 0xf000) | (word & 0xfff), (word >> 12) & 15
    return None


def references(img, low, high):
    lit, pairs = [], []
    for region in img.code_regions():
        base, data = region.address, region.data
        for i in range(0, len(data) - 3, 4):
            w = struct.unpack_from('<I', data, i)[0]
            if low <= w < high:
                lit.append(base + i)
            m = movw_movt(w)
            if m and m[0] == 'movw':
                for j in range(i + 4, min(i + 64, len(data) - 3), 4):
                    n = movw_movt(struct.unpack_from('<I', data, j)[0])
                    if n and n[0] == 'movt' and n[2] == m[2]:
                        value = n[1] << 16 | m[1]
                        if low <= value < high:
                            pairs.append((base + i, base + j, value))
                        break
    return lit, pairs


def disasm(img, address, before=24, after=40):
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    start = address - 4 * before
    code = img.read(start, 4 * (before + after))
    return ['%#x: %s %s' % (i.address, i.mnemonic, i.op_str) for i in md.disasm(code, start)]


def main(out):
    img = stock_image.load('x100t-111')
    table = rows(img)
    end = table[-1][0] + ROW
    body = table[:-1]
    present = {(w, h): (a, c) for a, w, h, c in body}
    dims = [(w, h) for _, w, h, _ in body]
    lit, pairs = references(img, TABLE, end)
    result = dict(
        firmware='x100t-111', table=hex(TABLE), end=hex(end), row_bytes=ROW, rows=len(body),
        terminator=list(struct.unpack('<3I', img.read(table[-1][0], ROW))),
        classes={c: sum(1 for r in body if r[3] == c) for c in sorted({r[3] for r in body})},
        duplicates=sorted({str(d) for d in dims if dims.count(d) > 1}),
        sorted_by_width=dims == sorted(dims), entries=[[hex(a), w, h, c] for a, w, h, c in body],
        stock={k: (v, present.get(v, (None, None))[1]) for k, v in STOCK.items()},
        added={k: (v, present.get(v, (None, None))[1]) for k, v in ADDED.items()},
        literal_references=[hex(a) for a in lit],
        movw_movt_references=[[hex(a), hex(b), hex(v)] for a, b, v in pairs],
        context={hex(a): disasm(img, a) for a in lit + [p[0] for p in pairs]})
    Path(out).write_text(json.dumps(result, indent=1) + '\n')
    print(len(body), 'rows; literal refs', result['literal_references'], 'movw/movt', result['movw_movt_references'])


if __name__ == '__main__':
    main(sys.argv[1])
