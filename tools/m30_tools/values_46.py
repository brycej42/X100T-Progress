# SPDX-License-Identifier: GPL-2.0-or-later
"""M30 Gate 5: the 83 -> 46 reconciliation and a deeper re-exploration of the 46 values inside the retained candidate.

Table: every one of the 83 M28 UNRESOLVED constructions with its M29 region (reports/m29-prov/unresolved_regions.json);
the 46 OVERLAP_RETAINED ones are the active set. Each active value is re-explored with the unchanged M26 explorer
logic at a larger depth and state budget (MAX_DEPTH 8, BUDGET 40000; M26 used 4 and 4000). A DEREFERENCED event is a
hazard. A value whose every explored path closes becomes PROVEN_NON_POINTER_EXPLORED (the M26 meaning: direct callees
only; globals, indirect calls and callers are not covered); any unresolved event keeps it UNKNOWN.
0x10BB480 ("A:\", address escape) is labeled UNSAFE_ESCAPE. Writes reports/m30-prov/values_46.json; refuses to
overwrite. Offline. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from m25_tools import pointer_scope as P
from m25_tools.exec_units import load_units
from m26_tools import pointer_scope_ip as IP

OUT = Path('reports/m30-prov/values_46.json')


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    regions = json.loads(Path('reports/m29-prov/unresolved_regions.json').read_text())['rows']
    m26 = {json.loads(l)['addr']: json.loads(l) for l in open('reports/m26-prov/pointer_scope_ip_sites.jsonl')}
    img = P.Image(load_units(executable_only=True))
    sites = {hex(a): (a, reg) for a, reg, *_ in P.scan_constructions(img)}
    IP.MAX_DEPTH, IP.BUDGET = 8, 40000
    table = []
    for r in regions:
        row = dict(addr=r['addr'], value=r['value'], unit=m26[r['addr']]['unit'], m29_region=r['region'],
                   m26_events=m26[r['addr']]['events'])
        if r['region'] == 'OVERLAP_RETAINED':
            a, reg = sites[r['addr']]
            x = IP.Explorer(img)
            x.explore(a + 4, {reg}, 0)
            cls = IP.classify(dict(x.events))
            row.update(deep_class=cls, deep_events=dict(x.events), deep_states=x.steps)
            row['status'] = ('UNSAFE_ESCAPE' if r['addr'] == '0x10bb480' else
                             'HAZARD' if cls == 'CANDIDATE_POINTER_DEREFERENCED' else
                             'PROVEN_NON_POINTER_EXPLORED' if cls == 'PROVEN_NON_POINTER_INTERPROCEDURAL' else 'UNKNOWN')
        else:
            row['status'] = 'EXCLUDED_REGION_VALUE'
        table.append(row)
    active = [t for t in table if t['m29_region'] == 'OVERLAP_RETAINED']
    summary = dict(total=len(table), active=len(active), excluded=len(table) - len(active),
                   deep_classes=dict(Counter(t['deep_class'] for t in active)),
                   statuses=dict(Counter(t['status'] for t in table)),
                   dereferenced=[t['addr'] for t in active if t['deep_class'] == 'CANDIDATE_POINTER_DEREFERENCED'],
                   proven_now=[t['addr'] for t in active if t['deep_class'] == 'PROVEN_NON_POINTER_INTERPROCEDURAL'])
    OUT.write_text(json.dumps(dict(schema='m30-values-46-1', limits=dict(max_depth=8, budget=40000), summary=summary, rows=table), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    run()
