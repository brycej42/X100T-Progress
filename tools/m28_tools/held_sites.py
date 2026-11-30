# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 Gate 1: the 1,028 PENDING_WITNESS sites, re-checked and tabulated.

For every site: the M27 independent checker is re-run here (STRICT and AAPCS), and must reproduce the M27 records
exactly, or the tool refuses. For AAPCS-only sites, every call crossed by the proof window is audited with
callee_save.Auditor. Flags:
  AAPCS_CONFIRMED                 proven NO_OVERLAP only when calls preserve r4-r11 and sp (M27 result reproduced)
  CALLEES_STRUCTURALLY_PRESERVE   every crossed callee passes the structural callee-save audit
  CALLEE_UNCHECKED:<reason>       at least one crossed callee fails the audit (the first reason is kept)
Ledger status is UNKNOWN for all 1,028: the audit carries a stated residual assumption (no aliasing store into save
slots), so it is evidence, not a promotion. Writes reports/m28-prov/held_sites.{json,csv}; refuses to overwrite.
Offline. No camera."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from m25_tools.exec_units import load_units
from m27_tools import witness_independent as W
from m28_tools.callee_save import Auditor

OUT = Path('reports/m28-prov')


def crossed_calls(units, E, site):
    out = []
    for a in range(W.window(units, E, site), site, 4):
        i = units.ins(a)
        if i.mnemonic.startswith(('bl', 'blx')) and not i.mnemonic.startswith(('bls', 'blt', 'ble', 'blo')):
            out.append(i.operands[0].imm & 0xFFFFFFFF if i.operands[0].type == 2 else None)
    return out


def run():
    if (OUT / 'held_sites.json').exists():
        raise SystemExit('refusing to overwrite')
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    auditor = Auditor(units)
    m27 = json.loads(Path('reports/m27-prov/witness_independent.json').read_text())['populations']
    rows, flags, callee_res = [], Counter(), {}
    for pop, p in m27.items():
        for old in p['rows']:
            site = int(old['addr'], 16)
            strict, _ = W.check(units, E, site, 'strict')
            aapcs, info = W.check(units, E, site, 'aapcs')
            if (strict, aapcs) != (old['strict'], old['aapcs']):
                raise SystemExit('M27 result not reproduced at %s' % old['addr'])
            row = dict(population=pop, addr=old['addr'], strict=strict, aapcs=aapcs, ledger='UNKNOWN', flags=[])
            if aapcs == 'VERIFIED_NO_OVERLAP':
                row['flags'].append('AAPCS_CONFIRMED')
                row['footprint'] = [hex(info['lo']), hex(info['hi'])]
                calls = crossed_calls(units, E, site)
                row['crossed_calls'] = [hex(c) if c is not None else 'indirect' for c in calls]
                bad = None
                for c in calls:
                    if c is None:
                        bad = bad or 'indirect call in window'
                        continue
                    if c not in callee_res:
                        callee_res[c] = auditor.check(c)
                    ok, why = callee_res[c]
                    if not ok:
                        bad = bad or ('%#x: %s' % (c, why))
                row['flags'].append('CALLEES_STRUCTURALLY_PRESERVE' if bad is None else 'CALLEE_UNCHECKED')
                if bad:
                    row['callee_reason'] = bad[:300]
                row['justification'] = ('base proven exact in a straight-line window; only crossed calls need r4-r11/sp '
                                        'preservation; ' + ('all crossed callees pass the structural audit'
                                                            if bad is None else 'a crossed callee fails the audit'))
            else:
                row['justification'] = 'base not determined by the straight-line window under either mode (%s)' % aapcs
            for f in row['flags'] or ['NONE']:
                flags[(pop, f)] += 1
            rows.append(row)
    summary = dict(schema='m28-held-sites-1', sites=len(rows), promoted=0,
                   flags={'%s/%s' % k: v for k, v in sorted(flags.items())},
                   callees_audited=len(callee_res), callees_pass=sum(ok for ok, _ in callee_res.values()),
                   callee_fail_reasons=dict(Counter(_root(w) for ok, w in callee_res.values() if not ok)),
                   differences_from_m27=0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'held_sites.json').write_text(json.dumps(dict(summary=summary, rows=rows,
                                                         callees={hex(c): dict(ok=ok, reason=w) for c, (ok, w) in sorted(callee_res.items())}), indent=1))
    with open(OUT / 'held_sites.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['population', 'addr', 'strict', 'aapcs', 'flags', 'ledger', 'justification'])
        for r in rows:
            w.writerow([r['population'], r['addr'], r['strict'], r['aapcs'], '+'.join(r['flags']), r['ledger'], r['justification']])
    print(json.dumps(summary, indent=1))


def _root(w):
    while w.startswith('callee '):
        w = w.split('(', 1)[1]
    return w.split(' at ')[0]


if __name__ == '__main__':
    run()
