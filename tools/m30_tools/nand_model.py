# SPDX-License-Identifier: GPL-2.0-or-later
"""M30 Gate 1: second-level model of every flash->RAM (NAND reader) call, against the M29 regions.

Builds on reports/m29_tools/table_copy.py (24 reader call sites). Facts located by disassembly (each checked by a test
that reads the instructions):
  TABLE LOADERS  destination is a table word: row = base + stride*index, (flash, blocks, dest), index bounded by cmp:
                 0x94e248 text (0xaecfb8, 12, <=34)   0x94e248 font (0xaed260 via map, 16, enabled rows only)
                 0x94e35c flashloader_overlay_action (0xaed180, 12, <=6)   0x94e444 (0xaecf94, 12, <=2)
  ARG LOADERS    the reader's destination is a register argument of the enclosing function; every direct caller of
                 that function is evaluated with the M27 straight-line STRICT evaluator:
                 0x94d208 r0, 0x94d56c r0, 0x94d6ec r0, 0x94de5c r0, 0x94e138 r2,
                 0x94e3a4 r1 (blocks from 0xaed290, 12, <=5), 0x94e404 r1 (blocks from 0xaed2d8, 8, <=5),
                 0x94f944 r1 (blocks from 0xaece38, 12, <=1)
  OBJECT LOADERS destination read from a run-time object ([obj+4]): 0x94d4e0, 0x94e23c, 0x94e350 -> UNKNOWN
  WRAPPER        0x94cd50 inside 0x94cd3c: forwards its caller's destination; no effect of its own
  EXACT          0x94d3cc (0x449c4000), 0x94decc (0xc6c0e0, 1 block) and the M29 exact sites
Monotonicity (stated assumption): the reader fills upward from its destination and a transfer is below 128 MiB, so an
exact destination whose physical address (0x40000000 alias removed) is >= 0x600000 cannot reach the candidate
whatever the length. Classes use reports/m29_tools/regions.py. Writes reports/m30-prov/nand_model.json; refuses to
overwrite. Offline. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from m27_tools import witness_independent as W
from m29_tools.regions import EXCLUDED, RETAINED, classify

OUT = Path('reports/m30-prov/nand_model.json')
BLOCK = 0x20000
FLASH_LIMIT = 128 << 20
TABLE_LOADERS = [  # site, function, table, stride, rows, field offsets (flash, blocks, dest)
    (0x94e2f4, 0x94e248, 0xaecfb8, 12, 35, (0, 4, 8)),
    (0x94e394, 0x94e35c, 0xaed180, 12, 7, (0, 4, 8)),
    (0x94e498, 0x94e444, 0xaecf94, 12, 3, (0, 4, 8)),
]
ARG_LOADERS = {  # function -> (reader site(s), destination argument register, length table or None)
    0x94d208: ((0x94d26c,), 0, None), 0x94d56c: ((0x94d5d0,), 0, None), 0x94d6ec: ((0x94d808,), 0, None),
    0x94de5c: ((0x94df20,), 0, None), 0x94e138: ((0x94e1b0,), 2, None),
    0x94e3a4: ((0x94e3e4,), 1, (0xaed290, 12, 6)), 0x94e404: ((0x94e434,), 1, (0xaed2d8, 8, 6)),
    0x94f944: ((0x94f984,), 1, (0xaece38, 12, 2)),
}
OBJECT_SITES = (0x94d4e0, 0x94e23c, 0x94e350)
WRAPPER_SITES = (0x94cd50,)


def physical(v):
    return v - 0x40000000 if 0x40000000 <= v < 0x80000000 else v


def effect(dest, length):
    """Region of a write starting at dest; length None means unknown (bounded by flash size, ascending)."""
    p = physical(dest)
    if length is not None:
        return classify(p, p + length), [hex(p), hex(p + length)]
    if p >= RETAINED[1]:
        return ('STOCK_COVERED_HAZARD' if p < EXCLUDED[1] else 'OUTSIDE_ABOVE_CANDIDATE'), [hex(p), 'unknown length']
    if p + FLASH_LIMIT <= RETAINED[0]:
        return 'OUTSIDE', [hex(p), 'unknown length']
    return 'UNKNOWN_LENGTH_MAY_REACH', [hex(p), 'unknown length']


def callers(units, target):
    out = []
    for name, base, data in units.units:
        n = len(data) // 4
        words = memoryview(data)[:n * 4].cast('I')
        for k in range(n):
            w = words[k]
            if (w >> 24) & 0xF != 0xB:
                continue
            a = base + 4 * k
            off = w & 0xFFFFFF
            if (a + 8 + (off - (1 << 24) if off & 0x800000 else off) * 4) & 0xFFFFFFFF == target:
                out.append(a)
    return out


def arg_at(units, E, site, reg):
    regs = {}
    unit = units.unit_of(site)
    for x in range(W.window(units, E, site), site, 4):
        W.step(units, units.ins(x), regs, 'strict', unit)
    return regs.get(reg)


def run():
    from m25_tools.exec_units import load_units
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    word = units.word
    rows = []
    for site, fn, table, stride, count, (f_flash, f_blocks, f_dest) in TABLE_LOADERS:
        for i in range(count):
            r = table + stride * i
            blocks, dest = word(r + f_blocks), word(r + f_dest)
            region, span = effect(dest, blocks * BLOCK)
            rows.append(dict(kind='TABLE', site=hex(site), function=hex(fn), row=hex(r), index=i, flash=hex(word(r + f_flash)),
                             blocks=blocks, span=span, region=region))
    for fn, (sites, reg, lengths) in ARG_LOADERS.items():
        max_len = None
        if lengths:
            base, stride, count = lengths
            max_len = max(word(base + stride * i + 4) for i in range(count)) * BLOCK
        found = callers(units, fn)
        if not found:      # reached only through function pointers or not at all: never drop it silently
            rows.append(dict(kind='ARG', site=hex(sites[0]), function=hex(fn), caller='no direct caller', region='UNKNOWN', span=None))
        for c in found:
            v = arg_at(units, E, c, reg)
            if v is None:
                rows.append(dict(kind='ARG', site=hex(sites[0]), function=hex(fn), caller=hex(c), region='UNKNOWN', span=None))
            else:
                region, span = effect(v, max_len)
                rows.append(dict(kind='ARG', site=hex(sites[0]), function=hex(fn), caller=hex(c), dest=hex(v), region=region, span=span))
    for s in OBJECT_SITES:
        rows.append(dict(kind='OBJECT', site=hex(s), region='UNKNOWN', span=None))
    for s in WRAPPER_SITES:
        rows.append(dict(kind='WRAPPER', site=hex(s), region='NO_OWN_EFFECT', span=None))
    rows.append(dict(kind='EXACT', site='0x94d3cc', dest='0x449c4000', region=effect(0x449c4000, None)[0], span=effect(0x449c4000, None)[1]))
    rows.append(dict(kind='EXACT', site='0x94decc', dest='0xc6c0e0', region=effect(0xc6c0e0, BLOCK)[0], span=effect(0xc6c0e0, BLOCK)[1]))
    summary = dict(rows=len(rows), by_kind=dict(Counter(r['kind'] for r in rows)), by_region=dict(Counter(r['region'] for r in rows)),
                   overlap_retained=[r for r in rows if r['region'] == 'OVERLAP_RETAINED'],
                   unknown=[(r['kind'], r['site'], r.get('caller')) for r in rows if r['region'].startswith('UNKNOWN')])
    OUT.write_text(json.dumps(dict(schema='m30-nand-model-1', retained=[hex(v) for v in RETAINED], summary=summary, rows=rows), indent=1))
    print(json.dumps({k: v for k, v in summary.items() if k != 'unknown'}, indent=1), len(summary['unknown']), 'unknown rows')


if __name__ == '__main__':
    run()
