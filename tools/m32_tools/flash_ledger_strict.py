# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 Gate 2: strict flash->RAM ledger (v2). Supersedes the M31 ledger's EXACT rule, which took a movw/movt pair near the
call as the destination without checking that the value reaches r2 at the call (F03 holds only under AAPCS; F10 has a
branch target between movw and movt).

For each of the 24 reader call sites, the destination (r2) and block count (r1) are evaluated with the M27 STRICT stepper
(no ABI assumption across calls, entry points restart the window). Categories:
  TABLE_*            the three table loaders and the disabled font path: unchanged from M31 (rows re-read from firmware)
  EXACT              r2 is a constant at the call; region from its physical address (ascending fill, see below)
  BOUNDED_OUTSIDE    r2's high half is fixed on every path into the call (checked instruction by instruction)
  WRAPPER            0x94cd50 inside 0x94cd3c
  UNKNOWN            anything else (argument, object field, value that must survive a call)
Ascending fill: an EXACT start at or above 0x600000 with unknown length is placed above the candidate. Evidence: every
reader write the emulator has recorded is ascending in whole 0x20000 blocks (M29 bank loads 0x600000 then 0x620000);
this is emulator evidence, not a device proof, and is reported per site. Offline. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'm17_tools')]
from m29_tools.regions import classify
from m30_tools.nand_model import BLOCK, arg_at, effect, physical
from m31_tools import flash_ledger as L

OUT = Path('reports/m32-prov/flash_ledger_strict.json')
# F10: on every path into 0x94decc, `movt r4, #0xc6` at the entry 0x94deb8 fixes r4[31:16]; r2 = r4, r1 = #1 follow.
BOUNDED = {0x94decc: dict(entry=0x94deb8, checks=[(0x94deb8, 'movt', 'r4, #0xc6'), (0x94dec0, 'mov', 'r1, #1'),
                                                    (0x94dec4, 'mov', 'r2, r4')], low=0xc60000, high=0xc70000, blocks=1)}


def bounded(units, site):
    b = BOUNDED[site]
    for addr, mnem, ops in b['checks']:
        i = units.ins(addr)
        if (i.mnemonic, i.op_str) != (mnem, ops):
            return None
    for a in range(b['entry'] + 4, site, 4):                       # nothing else writes r4/r2 between entry and call
        i = units.ins(a)
        if a not in (b['checks'][1][0], b['checks'][2][0]) and i.op_str.split(',')[0] in ('r4', 'r2'):
            return None
    lo, hi = b['low'], b['high'] + b['blocks'] * BLOCK
    return classify(lo, hi), [hex(lo), hex(hi)]


def build(units, E, sites, word=None):
    word = word or units.word
    table = {r['site']: r for r in L.build(word, sites)}
    out = []
    for site, callee in sites:
        row = dict(table[hex(site)])
        old = row['category']
        if old in ('LANGUAGE_BANK', 'FONT_BANK', 'FIXED_OTHER', 'TABLE_ROWS_DISABLED', 'WRAPPER', 'OVERLAP_RETAINED') and site not in L.EXACT_SITES:
            row['m32'] = old
        else:
            dest, blocks = arg_at(units, E, site, 2), arg_at(units, E, site, 1)
            row['strict_r2'] = hex(dest) if dest is not None else None
            row['strict_r1'] = hex(blocks) if blocks is not None else None
            if dest is not None:
                region, span = effect(dest, None if blocks is None else blocks * BLOCK)
                row.update(m32='OVERLAP_RETAINED' if region == 'OVERLAP_RETAINED' else 'EXACT', region=region, span=span,
                           ascending_fill_assumed=blocks is None)
            elif site in BOUNDED and bounded(units, site):
                region, span = bounded(units, site)
                row.update(m32='OVERLAP_RETAINED' if region == 'OVERLAP_RETAINED' else 'BOUNDED_OUTSIDE', region=region, span=span)
            else:
                row['m32'] = 'UNKNOWN'
        row['m31'] = old
        out.append(row)
    return out


def run():
    from m25_tools.exec_units import load_units
    from m27_tools import witness_independent as W
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    calls = json.loads(Path('reports/m29-prov/table_copy.json').read_text())['reader_calls']
    sites = [(int(c['site'], 16), int(c['callee'], 16)) for c in calls]
    ledger = build(units, W.entry_set(units), sites)
    counts = dict(Counter(r['m32'] for r in ledger))
    changed = [dict(id=r['id'], site=r['site'], m31=r['m31'], m32=r['m32']) for r in ledger
               if not (r['m31'] == r['m32'] or (r['m31'] == 'RUNTIME_UNKNOWN' and r['m32'] == 'UNKNOWN'))]
    OUT.write_text(json.dumps(dict(schema='m32-flash-ledger-strict-1', sites=len(ledger), counts=counts, changed=changed, ledger=ledger), indent=1))
    print(len(ledger), counts, changed)


if __name__ == '__main__':
    run()
