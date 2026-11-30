# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 1: the census (oracle v3 + CFG v2 + transfer v2, unchanged) classified against three intervals.

  control  RETIRED [0x4D0000,0x640000): must reproduce the recorded M26 v2 / M27 v3 totals exactly, or the run refuses.
  retained RETAINED [0x4D0000,0x600000): the candidate from M29 on.
  excluded EXCLUDED [0x600000,0x640000): the stock-covered hazard (reported, never called safe).
Only interval_domain.CAND_START/CAND_END change between arms. Narrowing is monotonic: a site may move toward
NO_OVERLAP only; any other transition refuses. Writes reports/m29-prov/retained_census.json; refuses to overwrite.
Offline. No camera."""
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
import interval_domain as D
from m26_tools import paired_recount as PR
from m26_tools.transfer_v2 import summarize_v2
from m27_tools import oracle_v3
from m29_tools.regions import EXCLUDED, RETAINED, RETIRED

OUT = Path('reports/m29-prov/retained_census.json')
RANK = {'NO_OVERLAP': 0, 'UNKNOWN': 1, 'MAY_OVERLAP': 2, 'OVERLAP': 3}


def arm(funcs, az, interval):
    D.CAND_START, D.CAND_END = interval
    try:
        return PR.census(funcs, az, 'B')
    finally:
        D.CAND_START, D.CAND_END = RETIRED


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    recorded = json.loads(Path('reports/m26-prov/recount_summary.json').read_text())['populations']
    img = PR.stock_image.load('x100t-111')
    _, source = PR.stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((PR.stock_image.ROOT / source).read_bytes()).hexdigest() == PR.FW
    pops = {
        'main': [(r.address, r.data) for r in img.regions if r.role in ('resident', 'resident-module', 'kernel')],
        'boot_overlays': [(u.address, u.data) for u in PR.load_units() if u.name in ('boot', 'overlay48', 'overlay4a', 'overlay4b')],
    }
    PR.V = oracle_v3
    report = {}
    for name, regions in pops.items():
        funcs = []
        for a, d in regions:
            funcs.extend(PR.functions_of(PR.stream_of(a, d)))
        az = PR.Analyzer(img)
        for fn in funcs:
            if len(fn) <= PR.MAX_FN and not any(isinstance(i, PR.Undec) for i in fn):
                az.summaries[fn[0].address] = summarize_v2(az, fn)
        out = {}
        for label, interval in (('control', RETIRED), ('retained', RETAINED), ('excluded', EXCLUDED)):
            sites, effects = arm(funcs, az, interval)
            out[label] = (sites, effects)
            print(name, label, dict(Counter(v[0] for v in sites.values())), flush=True)
        c_sites, c_eff = out['control']
        rec = recorded[name]['v2']
        control = dict(sites=len(c_sites), site_classes=dict(Counter(v[0] for v in c_sites.values())),
                       effects=sum(c_eff.values()), effect_classes=dict(c_eff))
        if control != {k: rec[k] for k in control}:
            raise SystemExit('control does not reproduce the recorded census for %s' % name)
        r_sites, r_eff = out['retained']
        if set(r_sites) != set(c_sites):
            raise SystemExit('population changed with the interval for %s' % name)
        trans = Counter((c_sites[a][0], r_sites[a][0]) for a in c_sites)
        bad = [k for k in trans if RANK[k[1]] > RANK[k[0]]]
        if bad:
            raise SystemExit('narrowing moved sites away from NO_OVERLAP: %s' % bad)
        x_sites, x_eff = out['excluded']
        report[name] = dict(
            sites=len(c_sites), control_reproduces_recorded=True,
            retained=dict(site_classes=dict(Counter(v[0] for v in r_sites.values())), effects=sum(r_eff.values()), effect_classes=dict(r_eff),
                          definite=sorted(hex(a) for a, v in r_sites.items() if v[0] == 'OVERLAP'),
                          may=sorted(hex(a) for a, v in r_sites.items() if v[0] == 'MAY_OVERLAP')),
            excluded=dict(site_classes=dict(Counter(v[0] for v in x_sites.values())),
                          definite=sorted(hex(a) for a, v in x_sites.items() if v[0] == 'OVERLAP'),
                          may=sorted(hex(a) for a, v in x_sites.items() if v[0] == 'MAY_OVERLAP')),
            transitions_control_to_retained={'%s->%s' % k: v for k, v in sorted(trans.items())})
    OUT.write_text(json.dumps(dict(schema='m29-retained-census-1', retained=[hex(v) for v in RETAINED],
                                   excluded=[hex(v) for v in EXCLUDED], retired=[hex(v) for v in RETIRED], populations=report), indent=1))


if __name__ == '__main__':
    run()
