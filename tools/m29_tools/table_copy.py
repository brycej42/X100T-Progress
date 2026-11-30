# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 2: memory effects of the table-driven NAND copies the instruction-level census cannot see.

Independent code path (no census, transfer or witness logic). Located statically in X100T 1.11:
  language loader 0x94e248(r0 = language index): refuses index > 0x22 (35 languages: 0..34).
    font bank:  k = word[0xaed1d4 + 4*index]; row = 0xaed260 + 16*k = (flash, blocks, dest, enabled);
                loads only when enabled != 0 (and k differs from the resident bank word 0xb66ca4)
    text bank:  row = 0xaecfb8 + 12*index = (flash, blocks, dest); always loads
  both call 0x94cd3c(flash >> 17, blocks, dest, 0) -> NAND reader 0x94cc64. A block is 0x20000 bytes (the 17-bit shift
  of the flash offset; the emulator's pure-stock boot filled exactly 2 blocks = 0x40000 at 0x600000, M28).
Every other call to the NAND readers is enumerated and its destination argument classified with the M27 straight-line
evaluator: EXACT (constant), or UNKNOWN (run-time). Regions: RETAINED [0x4D0000,0x600000) (the candidate),
EXCLUDED [0x600000,0x640000) (stock-covered hazard). Writes reports/m29-prov/table_copy.json; refuses to overwrite.
Offline. No camera."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from m27_tools import witness_independent as W

OUT = Path('reports/m29-prov/table_copy.json')
RETAINED = (0x4D0000, 0x600000)
EXCLUDED = (0x600000, 0x640000)
BLOCK = 0x20000
LANGUAGES = 35
TEXT_TABLE, FONT_MAP, FONT_TABLE = 0xaecfb8, 0xaed1d4, 0xaed260
READERS = (0x94cd3c, 0x94cc64)


def region(lo, hi):
    """Where a byte range [lo, hi) falls. A range touching the retained candidate is OVERLAP_RETAINED."""
    if lo < RETAINED[1] and hi > RETAINED[0]:
        return 'OVERLAP_RETAINED'
    if lo < EXCLUDED[1] and hi > EXCLUDED[0]:
        return 'STOCK_COVERED_HAZARD'
    return 'OUTSIDE'


def text_effects(word):
    out = []
    for index in range(LANGUAGES):
        row = TEXT_TABLE + 12 * index
        flash, blocks, dest = word(row), word(row + 4), word(row + 8)
        lo, hi = dest, dest + blocks * BLOCK
        out.append(dict(language=index, row=hex(row), flash=hex(flash), blocks=blocks, dest=[hex(lo), hex(hi)], region=region(lo, hi)))
    return out


def font_effects(word):
    out = []
    for index in range(LANGUAGES):
        k = word(FONT_MAP + 4 * index)
        row = FONT_TABLE + 16 * k
        flash, blocks, dest, enabled = (word(row + 4 * j) for j in range(4))
        lo, hi = dest, dest + blocks * BLOCK
        out.append(dict(language=index, bank=k, row=hex(row), flash=hex(flash), blocks=blocks, dest=[hex(lo), hex(hi)],
                        enabled=enabled, region=region(lo, hi) if enabled else 'NOT_LOADED'))
    return out


def reader_calls(units, E):
    """Every bl to a NAND reader; destination r2 and block count r1 from the straight-line evaluator."""
    rows = []
    for name, base, data in units.units:
        n = len(data) // 4
        words = memoryview(data)[:n * 4].cast('I')
        for k in range(n):
            w = words[k]
            if (w >> 24) & 0xF != 0xB:
                continue
            a = base + 4 * k
            off = w & 0xFFFFFF
            t = (a + 8 + (off - (1 << 24) if off & 0x800000 else off) * 4) & 0xFFFFFFFF
            if t not in READERS:
                continue
            start = W.window(units, E, a)
            regs = {}
            unit = units.unit_of(a)
            for x in range(start, a, 4):
                W.step(units, units.ins(x), regs, 'strict', unit)
            dest, blocks = regs.get(2), regs.get(1)
            row = dict(site=hex(a), unit=name, callee=hex(t), window=(a - start) // 4)
            if dest is not None and blocks is not None:
                row.update(kind='EXACT', dest=[hex(dest), hex(dest + blocks * BLOCK)], region=region(dest, dest + blocks * BLOCK))
            elif dest is not None:
                row.update(kind='EXACT_DEST_UNKNOWN_LENGTH', dest=hex(dest),
                           region='OVERLAP_RETAINED' if dest < RETAINED[1] else region(dest, dest + 1))
            else:
                row.update(kind='UNKNOWN', region='UNKNOWN')
            rows.append(row)
    return rows


def run():
    from m25_tools.exec_units import load_units
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    text, font, calls = text_effects(units.word), font_effects(units.word), reader_calls(units, E)
    modeled = {'0x94e2f4': 'text bank (table model)', '0x94e2b4': 'font bank (table model)'}
    for c in calls:
        if c['site'] in modeled:
            c['model'] = modeled[c['site']]
    summary = dict(
        text_rows=len(text), text_regions={r: sum(e['region'] == r for e in text) for r in sorted({e['region'] for e in text})},
        text_destinations=sorted({e['dest'][0] + '-' + e['dest'][1] for e in text}),
        font_regions={r: sum(e['region'] == r for e in font) for r in sorted({e['region'] for e in font})},
        font_destinations=sorted({e['dest'][0] + '-' + e['dest'][1] for e in font if e['enabled']}),
        reader_calls=len(calls), reader_call_kinds={k: sum(c['kind'] == k for c in calls) for k in sorted({c['kind'] for c in calls})},
        reader_calls_overlapping_retained=[c['site'] for c in calls if c['region'] == 'OVERLAP_RETAINED'],
        unknown_reader_calls=[c['site'] for c in calls if c['kind'] == 'UNKNOWN'])
    OUT.write_text(json.dumps(dict(schema='m29-table-copy-1', retained=[hex(v) for v in RETAINED], excluded=[hex(v) for v in EXCLUDED],
                                   block_bytes=BLOCK, summary=summary, text=text, font=font, reader_calls=calls), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    run()
