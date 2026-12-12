# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: the X100T 1.11 tone gain grid and its stock reader (X100T_M71_EXTENDED_TONE.md). Read only.

    python reports/m71_tools/gain_grid.py OUT.json

Static facts (stock image, reports/m70_tools/armdis.py):
  0x93b4cc(key r0, out r1): linear search of the keyed table at 0xb6289c (entry count word at 0xb654e4) for key, then
    copies the entry's 22 halfwords (+4..+0x2f) to out; an unknown key copies entry 0. Its loop load at 0x93b514 is the
    only reader of the grid observed in qual71t (three shots, three films).
  0x109bf18(out r0, keyA r1, keyB r2, t r3): looks both keys up into 0x152f594 / 0x152f5c0 and writes, per halfword,
    out[i] = A[i] + (((B[i] - A[i]) * t + 0x40) >> 7) (low 16 bits stored), a 7-bit per-field linear blend.
Entries 0..99 are keyed HL_index * 20 + SH_index * 4 + variant, index order (0, -1, -2, +1, +2); SH sets halfwords
0..12, HL sets 13..21; 0x200 is unity. This script decodes the grid, checks the decode against M70's recorded still
engine words (reports/m70-prov/measure/isp-words.json), and evaluates the M71 half-step candidate (the stock blend
rule at t = 64 between adjacent integer levels) for range, betweenness, monotonicity and integer identity."""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402

BASE, COUNT_WORD, ENTRY, FIELDS = 0xb6289c, 0xb654e4, 0x30, 22
ORDER = (0, -1, -2, 1, 2)                    # level of index 0..4
SH_FIELDS, HL_FIELDS = range(0, 13), range(13, 22)


def blend(a, b, t):
    """0x109bf18's per-field rule, including its 16-bit store."""
    return [(x + (((y - x) * t + 0x40) >> 7)) & 0xFFFF for x, y in zip(a, b)]


def grid(img):
    n = img.u32(COUNT_WORD)
    rows = {}
    for i in range(n):
        a = BASE + ENTRY * i
        key = img.u32(a)
        rows[key] = list(struct.unpack('<22H', img.read(a + 4, 44)))
    return n, rows


def key(hl, sh, variant):
    return ORDER.index(hl) * 20 + ORDER.index(sh) * 4 + variant


def main(out):
    img = stock_image.load('x100t-111')
    n, rows = grid(img)
    res = dict(base=hex(BASE), entries=n, keys_0_99=all(k in rows for k in range(100)))
    # structure: SH fields depend only on SH, HL fields only on HL
    # not separable: the fields each control owns vary by variant, so half steps blend whole entries
    shared = {}
    for v in range(4):
        shared[v] = sorted({i for hl in ORDER for sh in ORDER for i in range(FIELDS)
                            if rows[key(hl, sh, v)][i] != rows[key(hl, 0, v)][i]
                            and rows[key(hl, sh, v)][i] != rows[key(0, sh, v)][i]})
    res['fields_depending_on_both_controls'] = shared
    # check against M70's recorded FFF44108..130 words (variant 1 at the M70 exposure)
    words = json.loads((DEV / 'reports/m70-prov/measure/isp-words.json').read_text())
    checks = {}
    for rec in words:
        g = rec['gain_table']
        vals = []
        for a in range(0xFFF44108, 0xFFF44134, 4):
            x = int(g[f'{a:#x}'], 16)
            vals += [x & 0x1FFF, (x >> 16) & 0x1FFF]
        name = rec['run']
        hits = [k for k, r in rows.items() if r == vals]
        checks[name] = hits
    res['m70_word_matches'] = checks
    # half steps
    report = []
    ok_range = ok_between = ok_mono = ok_ident = True
    stock_nonmono = []
    for v in range(4):
        for which, fields in (('HL', HL_FIELDS), ('SH', SH_FIELDS)):
            levels = [-2, -1, 0, 1, 2]
            def row(lv):
                return rows[key(lv, 0, v)] if which == 'HL' else rows[key(0, lv, v)]
            for lo, hi in zip(levels, levels[1:]):
                a, b = row(lo), row(hi)
                h = blend(a, b, 64)
                ok_ident &= blend(a, b, 0) == a and blend(a, b, 128) == b
                ok_range &= all(0 <= x <= 0x1FFF for x in h)
                ok_between &= all(min(x, y) <= z <= max(x, y) for x, y, z in zip(a, b, h))
                report.append(dict(variant=v, control=which, half=(lo + hi) / 2, fields=h,
                                   changed=[i for i in fields if a[i] != b[i]],
                                   max_step=max(abs(x - y) for x, y in zip(a, b))))
            seq = [row(lv) for lv in levels]
            for i in fields:
                col = []
                for j, lv in enumerate(levels):
                    col.append(seq[j][i])
                    if j < 4:
                        col.append(blend(seq[j], seq[j + 1], 64)[i])
                d = [y - x for x, y in zip(col, col[1:])]
                stock = col[::2]
                ds = [y - x for x, y in zip(stock, stock[1:])]
                if all(x >= 0 for x in ds) or all(x <= 0 for x in ds):
                    ok_mono &= all(x >= 0 for x in d) or all(x <= 0 for x in d)
                else:
                    stock_nonmono.append(dict(variant=v, control=which, field=i, levels=stock))
    res.update(half_steps=report, all_in_13_bits=ok_range, between_neighbors=ok_between,
               monotonic_where_stock_is=ok_mono,
               stock_nonmonotonic_fields=stock_nonmono, endpoints_exact=ok_ident)
    Path(out).write_text(json.dumps(res, indent=1))
    print({k: v for k, v in res.items() if k != 'half_steps'})


if __name__ == '__main__':
    main(sys.argv[1])
