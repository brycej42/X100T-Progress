# SPDX-License-Identifier: GPL-2.0-or-later
"""M27: controlled measurement of the block-direction defect (oracle v2 -> oracle v3).

Arm B  = the M26 v2 pipeline exactly (oracle v2 + CFG v2 + transfer_v2): a control that must reproduce the recorded
         reports/m26-prov/recount_summary.json v2 totals exactly, or the run refuses.
Arm B3 = the same functions, summaries, CFG and transfer, with oracle v3. The ONLY difference is the LDM/STM layout.
Every per-site difference is attributed; a difference at a site that is not a general-register LDM/STM is an error.
Writes reports/m27-prov/block_direction_{summary.json,<pop>_changes.jsonl}; refuses to overwrite. Offline. No camera."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent / 'm19_tools'))
sys.path.insert(0, 'src')
from m26_tools import paired_recount as PR
from m26_tools import oracle_v2
from m26_tools.transfer_v2 import summarize_v2
from m27_tools import oracle_v3

OUT = Path('reports/m27-prov')


def is_general_block(word):
    return ((word >> 25) & 7) == 0b100 and ((word >> 16) & 0xF) != 15 and (word >> 28) != 0xF


def run():
    summary_path = OUT / 'block_direction_summary.json'
    if summary_path.exists():
        raise SystemExit('refusing to overwrite %s' % summary_path)
    recorded = json.loads(Path('reports/m26-prov/recount_summary.json').read_text())['populations']
    img = PR.stock_image.load('x100t-111')
    _, source = PR.stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((PR.stock_image.ROOT / source).read_bytes()).hexdigest() == PR.FW, 'hash mismatch'
    pops = {
        'main': [(r.address, r.data) for r in img.regions if r.role in ('resident', 'resident-module', 'kernel')],
        'boot_overlays': [(u.address, u.data) for u in PR.load_units() if u.name in ('boot', 'overlay48', 'overlay4a', 'overlay4b')],
    }
    report = {}
    for name, regions in pops.items():
        funcs = []
        for a, d in regions:
            funcs.extend(PR.functions_of(PR.stream_of(a, d)))
        az = PR.Analyzer(img)
        for fn in funcs:
            if len(fn) <= PR.MAX_FN and not any(isinstance(i, PR.Undec) for i in fn):
                az.summaries[fn[0].address] = summarize_v2(az, fn)
        PR.V = oracle_v2
        B, effB = PR.census(funcs, az, 'B')
        rec = recorded[name]['v2']
        control = dict(sites=len(B), site_classes=dict(Counter(v[0] for v in B.values())), effects=sum(effB.values()),
                       effect_classes=dict(effB))
        if control != {k: rec[k] for k in control}:
            raise SystemExit('control arm does not reproduce the recorded M26 v2 census for %s' % name)
        PR.V = oracle_v3
        B3, eff3 = PR.census(funcs, az, 'B')
        PR.V = oracle_v2
        words = {}
        for a, d in regions:
            for off in range(0, len(d) - 3, 4):
                words[a + off] = int.from_bytes(d[off:off + 4], 'little')
        trans, changed, stray = Counter(), [], []
        for addr in sorted(set(B) | set(B3)):
            kb = B[addr][0] if addr in B else 'NOT_A_SITE'
            k3 = B3[addr][0] if addr in B3 else 'NOT_A_SITE'
            trans['%s->%s' % (kb, k3)] += 1
            if kb != k3:
                w = words[addr]
                row = dict(addr=hex(addr), v2=kb, v3=k3, word='%08x' % w, form=B[addr][2],
                           layout={(0, 1): 'IA', (1, 1): 'IB', (0, 0): 'DA', (1, 0): 'DB'}[((w >> 24) & 1, (w >> 23) & 1)])
                changed.append(row)
                if not is_general_block(w):
                    stray.append(row)
        if stray:
            raise SystemExit('%d changes outside general-register LDM/STM in %s' % (len(stray), name))
        with open(OUT / ('block_direction_%s_changes.jsonl' % name), 'w', newline='\n') as f:
            for c in changed:
                f.write(json.dumps(c) + '\n')
        report[name] = dict(control_reproduces_m26_v2=True,
                            v3=dict(sites=len(B3), site_classes=dict(Counter(v[0] for v in B3.values())),
                                    effects=sum(eff3.values()), effect_classes=dict(eff3)),
                            transitions=dict(sorted(trans.items())), changed_sites=len(changed),
                            changed_by_layout=dict(Counter(c['layout'] for c in changed)),
                            definite_v3=sorted(hex(a) for a, v in B3.items() if v[0] == 'OVERLAP'),
                            may_v3=sorted(hex(a) for a, v in B3.items() if v[0] == 'MAY_OVERLAP'))
        print(name, json.dumps({k: report[name][k] for k in ('v3', 'changed_sites', 'changed_by_layout', 'definite_v3', 'may_v3')}))
    summary_path.write_text(json.dumps(dict(schema='m27-block-direction-1', firmware_sha256=PR.FW, populations=report), indent=1))


if __name__ == '__main__':
    run()
