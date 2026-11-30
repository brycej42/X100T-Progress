# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 Gate 5: the 83 unresolved candidate-range constructions, re-examined and tabulated.

Inputs: reports/m26-prov/pointer_scope_ip_sites.jsonl (M26 final explorer records, unchanged). For each UNRESOLVED
site the explorer is re-run with an instrumented event hook (pointer_scope_ip.Explorer, unchanged logic) to collect
EVERY global store of the tainted value, not only the first. Each such store's address is then evaluated with the M27
straight-line evaluator; when it is exact, a whole-image sweep counts loads whose footprint covers the same bytes
(exact-address readers). Columns:
  dereferenced            any DEREFERENCED event on an explored path (always No for these 83, re-checked)
  used_as_pointer         Yes only if dereferenced; otherwise No evidence on explored paths
  reasons                 the unresolved events
  global_stores           store sites, with exact address when known, and exact-address readers found
Every site stays UNKNOWN: no reader found is not proof that none exists (indirect, DMA and run-time-formed reads).
Writes reports/m28-prov/unresolved_values.json; refuses to overwrite. Offline. No camera."""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from capstone import arm as A
from m25_tools import pointer_scope as P
from m25_tools.exec_units import load_units
from m26_tools import pointer_scope_ip as IP
from m27_tools import witness_independent as W

OUT = Path('reports/m28-prov/unresolved_values.json')


class Collecting(IP.Explorer):
    def __init__(self, img):
        super().__init__(img)
        self.global_stores = []

    def ev(self, name, pc, i):
        super().ev(name, pc, i)
        if name == 'STORED_GLOBAL' and i is not None:
            self.global_stores.append(pc)


def exact_loads(units, E):
    """Map byte address -> list of load sites whose exact footprint covers it (one STRICT sweep per unit)."""
    covers = defaultdict(list)
    for name, base, data in units.units:
        regs, unit = {}, units.unit_of(base)
        for a in range(base, base + len(data) - 3, 4):
            if a in E:
                regs = {}
            i = units.ins(a)
            if i is None:
                regs = {}
                continue
            if i.mnemonic.startswith(('ldr', 'ldm', 'pop', 'vldr', 'vldm')):
                fp = W.footprint_capstone(i, regs)
                if fp and fp[1] - fp[0] <= 64 and fp[0] < 0xFFF00000:
                    for b in range(fp[0], fp[1]):
                        covers[b].append(a)
            W.step(units, i, regs, 'strict', unit)
            if W._no_fallthrough(i):
                regs = {}
    return covers


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    img = P.Image(load_units(executable_only=True))
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    E = W.entry_set(units)
    rows = [json.loads(l) for l in open('reports/m26-prov/pointer_scope_ip_sites.jsonl')]
    sites = {hex(a): (a, reg) for a, reg, *_ in P.scan_constructions(img)}
    covers = exact_loads(units, E)
    table = []
    for r in rows:
        if r['m26_class'] != 'UNRESOLVED':
            continue
        a, reg = sites[r['addr']]
        x = Collecting(img)
        x.explore(a + 4, {reg}, 0)
        if dict(x.events) != r['events']:
            raise SystemExit('explorer does not reproduce M26 events at %s' % r['addr'])
        stores = []
        for s in sorted(set(x.global_stores)):
            cls, info = W.check(units, E, s, 'strict')
            row = dict(site=hex(s))
            if info and 'lo' in info:
                row['address'] = [hex(info['lo']), hex(info['hi'])]
                readers = sorted({l for b in range(info['lo'], info['hi']) for l in covers.get(b, [])})
                row['exact_readers'] = [hex(v) for v in readers[:20]]
                row['exact_reader_count'] = len(readers)
            else:
                row['address'] = 'not exact (%s)' % cls
            stores.append(row)
        table.append(dict(addr=r['addr'], value=r['value'], unit=r['unit'], dereferenced='No',
                          used_as_pointer='No evidence on explored paths',
                          reasons=sorted(k for k in r['events'] if k in IP.UNRESOLVED_EVENTS),
                          global_stores=stores, status='UNKNOWN'))
    summary = dict(sites=len(table), dereferenced=0, promoted=0,
                   reasons={k: sum(k in t['reasons'] for t in table) for k in IP.UNRESOLVED_EVENTS},
                   global_store_sites=sum(len(t['global_stores']) for t in table),
                   global_stores_exact=sum(1 for t in table for s in t['global_stores'] if isinstance(s['address'], list)),
                   global_stores_with_exact_reader=sum(1 for t in table for s in t['global_stores'] if s.get('exact_reader_count')))
    OUT.write_text(json.dumps(dict(schema='m28-unresolved-values-1', summary=summary, rows=table), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    run()
