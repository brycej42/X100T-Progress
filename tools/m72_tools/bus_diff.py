# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: compare two runs' bus transaction watches (experimental/m63_loader/run.py BW/BWE, M71). Read only.

    python reports/m72_tools/bus_diff.py RUN_A RUN_B [OUT.json]

For each run, every accepted write's final value per address (and the writing PCs) is collected from bus00.json.
Prints the addresses whose final value differs, or that only one run wrote, with both values and writer PCs."""
import json
import sys
from pathlib import Path


def final_writes(run):
    data = json.loads((Path(run) / 'bus00.json').read_text())
    out = {}
    for t in data['transactions']:
        if t['operation'] != 'write' or not t['accepted']:
            continue
        a = t['address']
        v, pcs, n = out.get(a, (None, set(), 0))
        pcs.add(t['pc'])
        out[a] = (t['value'], pcs, n + 1)
    return out, len(data['transactions']), data.get('omitted', 0)


def diff(a, b):
    wa, na, oa = final_writes(a)
    wb, nb, ob = final_writes(b)
    rows = []
    for addr in sorted(set(wa) | set(wb)):
        va, vb = wa.get(addr), wb.get(addr)
        if va and vb and va[0] == vb[0]:
            continue
        rows.append(dict(address=hex(addr),
                         a=None if not va else hex(va[0]), b=None if not vb else hex(vb[0]),
                         a_pcs=sorted(hex(p) for p in (va[1] if va else ())), b_pcs=sorted(hex(p) for p in (vb[1] if vb else ())),
                         a_writes=va[2] if va else 0, b_writes=vb[2] if vb else 0))
    return dict(a=str(a), b=str(b), a_transactions=na, b_transactions=nb, a_omitted=oa, b_omitted=ob,
                a_addresses=len(wa), b_addresses=len(wb), differing=rows)


if __name__ == '__main__':
    result = diff(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps(result, indent=1))
    print(f"{result['a_transactions']} / {result['b_transactions']} transactions, omitted {result['a_omitted']} / {result['b_omitted']}; "
          f"{result['a_addresses']} / {result['b_addresses']} addresses; {len(result['differing'])} differ")
    for r in result['differing']:
        print(r['address'], r['a'], '->', r['b'], r['a_pcs'], r['b_pcs'])
