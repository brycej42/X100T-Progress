# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 Gate 5: flash ledger v3 = the M32 strict ledger, with F16 (0x94e23c) and F19 (0x94e350) resolved through the
firmware's static section table when every check below holds; otherwise they stay UNKNOWN.

Checks (all from firmware bytes; the decoded unit `section_table` is loaded at 0x8A0000, its pointer word -> 0x408A0040):
  1. The site's 0x920974 call takes a constant id in r0 (strict evaluation): F16 -> 2, F19 -> 3.
  2. Between that call and the reader call, the loader computes r2 = [e+4], r1 = ([e+0x18] + 0x1ffff) >> 17,
     r0 = [e+0x14] >> 17 from the returned entry, with no other call (instructions checked one by one).
  3. The entry with that id is read from the unit: destination, byte length and flash offset.
Stated assumptions (each with evidence in reports/m34-prov/directory*, not a proof):
  A. RAM holds the unit's bytes when the loaders run: the 0x20000-byte device load at 0x8A0000 at boot, the table read
     back after boot equal to the unit, and no write to the entries [0x8A0040,0x8A016C) after that load in a watched boot.
  B. The loaders run only at boot (reader trace: F16 and F19 hit once each at boot, not on a language change).
  C. Ascending whole-block fill (as for every reader destination; emulator evidence, not a device proof).
Category BOUNDED_STATIC_TABLE counts as resolved-under-assumptions, never as proven. Offline. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'm17_tools')]
from m29_tools.regions import classify
from m30_tools.nand_model import BLOCK, arg_at
from m32_tools import flash_ledger_strict as S

OUT = Path('reports/m34-prov/flash_ledger_m34.json')
LOOKUP, TABLE_UNIT, TABLE = 0x920974, 'section_table', 0x8A0040
SITES = {0x94e23c: dict(call=0x94e200, id=2), 0x94e350: dict(call=0x94e314, id=3)}
SHAPE = [('subs', 'r3, r0, #0'), ('bne', None), ('b', None), ('ldr', 'r0, [r3, #0x14]'), ('ldr', 'r2, [r3, #0x18]'),
         ('movw', 'r1, #0xffff'), ('movt', 'r1, #1'), ('add', 'r1, r2, r1'), ('ldr', 'r2, [r3, #4]'), ('mov', 'r3, #1'),
         ('str', 'r3, [sp]'), ('lsr', 'r0, r0, #0x11'), ('lsr', 'r1, r1, #0x11'), ('mov', 'r3, #0'), ('bl', '#0x94cc64')]


def entry(table_bytes, ident):
    for k in range(64):
        w = [int.from_bytes(table_bytes[0x24 * k + 4 * j:0x24 * k + 4 * j + 4], 'little') for j in range(9)]
        if w[0] == 0xFFFFFFFF:
            return None
        if w[0] == ident:
            return dict(index=k, dest=w[1], flash=w[5], length=w[6])
    return None


def resolve(units, E, table_bytes, site):
    s = SITES[site]
    i = units.ins(s['call'])
    if (i.mnemonic, i.op_str) != ('bl', '#%#x' % LOOKUP) or arg_at(units, E, s['call'], 0) != s['id']:
        return None, 'id is not a constant at the lookup call'
    for k, (mnem, ops) in enumerate(SHAPE):
        i = units.ins(s['call'] + 4 + 4 * k)
        if i.mnemonic != mnem or (ops is not None and i.op_str != ops):
            return None, 'loader shape differs at %#x' % (s['call'] + 4 + 4 * k)
    if s['call'] + 4 + 4 * (len(SHAPE) - 1) != site:
        return None, 'reader call is not where expected'
    e = entry(table_bytes, s['id'])
    if e is None:
        return None, 'no entry with id %d' % s['id']
    blocks = (e['length'] + BLOCK - 1) // BLOCK
    lo = e['dest'] & ~(1 << 30)
    hi = lo + blocks * BLOCK
    return dict(id=s['id'], entry=e['index'], dest=hex(e['dest']), length=hex(e['length']), flash=hex(e['flash']),
                blocks=blocks, span=[hex(lo), hex(hi)], region=classify(lo, hi)), None


def build(units, E, sites, table_bytes):
    rows = S.build(units, E, sites)
    for r in rows:
        r['m32'] = r['m32']
        site = int(r['site'], 16)
        if site in SITES:
            got, why = resolve(units, E, table_bytes, site)
            if got is None:
                r['m34'], r['m34_reason'] = 'UNKNOWN', why
            else:
                r.update(static_table=got)
                r['m34'] = 'OVERLAP_RETAINED' if got['region'] == 'OVERLAP_RETAINED' else 'BOUNDED_STATIC_TABLE'
        else:
            r['m34'] = r['m32']
    return rows


def table_bytes_from_firmware():
    from m25_tools.exec_units import load_units
    unit = [u for u in load_units(executable_only=False) if u.name == TABLE_UNIT][0]
    off = TABLE - unit.address
    return bytes(unit.data)[off:off + 0x24 * 64]


def run():
    from m25_tools.exec_units import load_units
    from m27_tools import witness_independent as W
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    calls = json.loads(Path('reports/m29-prov/table_copy.json').read_text())['reader_calls']
    sites = [(int(c['site'], 16), int(c['callee'], 16)) for c in calls]
    rows = build(units, W.entry_set(units), sites, table_bytes_from_firmware())
    counts = dict(Counter(r['m34'] for r in rows))
    changed = [dict(id=r['id'], site=r['site'], m32=r['m32'], m34=r['m34'], span=r.get('static_table', {}).get('span'))
               for r in rows if r['m32'] != r['m34']]
    OUT.write_text(json.dumps(dict(schema='m34-flash-ledger-1', sites=len(rows), counts=counts, changed=changed,
                                   assumptions=['A: RAM holds the firmware section_table bytes when F16/F19 run',
                                                'B: F16/F19 run only at boot', 'C: ascending whole-block fill'],
                                   ledger=rows), indent=1))
    print(len(rows), counts, changed)


if __name__ == '__main__':
    run()
