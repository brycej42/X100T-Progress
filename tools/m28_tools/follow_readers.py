# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 Gate 5 follow-up: for every exact-address reader of a stored unresolved value (unresolved_values.json), taint
the loaded register and explore forward with the unchanged M26 explorer (pointer_scope_ip.Explorer, depth 4).
Any DEREFERENCED event is a candidate-pointer hazard. Nothing is promoted: other, non-exact readers may exist.
Writes reports/m28-prov/follow_readers.json; refuses to overwrite. Offline. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from capstone import arm as A
from m25_tools import pointer_scope as P
from m25_tools.exec_units import load_units
from m26_tools import pointer_scope_ip as IP

OUT = Path('reports/m28-prov/follow_readers.json')


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    img = P.Image(load_units(executable_only=True))
    t = json.loads(Path('reports/m28-prov/unresolved_values.json').read_text())
    readers = sorted({int(x, 16) for r in t['rows'] for s in r['global_stores'] for x in s.get('exact_readers', [])})
    rows, classes = [], Counter()
    for a in readers:
        i = img.ins(a)
        if i is None or not i.mnemonic.startswith('ldr') or i.operands[0].type != A.ARM_OP_REG:
            rows.append(dict(reader=hex(a), result='not a single-register load'))
            classes['not a single-register load'] += 1
            continue
        x = IP.Explorer(img)
        x.explore(a + 4, {i.operands[0].reg}, 0)
        cls = IP.classify(dict(x.events))
        classes[cls] += 1
        rows.append(dict(reader=hex(a), insn='%s %s' % (i.mnemonic, i.op_str), result=cls, events=dict(x.events),
                         first={k: v for k, v in x.first.items()}))
    OUT.write_text(json.dumps(dict(schema='m28-follow-readers-1', readers=len(readers), classes=dict(classes), rows=rows), indent=1))
    print(len(readers), dict(classes))


if __name__ == '__main__':
    run()
