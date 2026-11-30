# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 4: candidate-overlap census over the upstream-executable units that the M19-M24 census never
analysed: boot (0x0-0x20000; not loaded by stock_image) and overlays 48 / 4a / 4b (0x1980000-0x1F3A1E0;
outside the census roles). Unit bytes are hash-verified against the upstream fujimod boot-patch facts.

Same machinery as the M21/M22 end-to-end census (reports/m21_tools/effect_census.py): independent oracle
effects, Capstone-undecodable words kept as havoc markers, CFG worklist fixpoint with widening, one-to-many
effect expansion, full-footprint overlap. The immutable-firmware points-to source stays the stock_image
resident/kernel regions; loads from boot or overlay addresses are TOP (overlays are loaded at run time).

Writes reports/m25-prov/scope_extension_census.json (+ witnesses). A DEFINITE overlap halts promotion and is
reported for investigation. Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent / 'm19_tools'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import capstone
import interval_domain as D
from m19_effective_address import Analyzer, is_fn_start, MAX_FN, ARGS
from m21_tools.effect_census import Undec, cfg_blocks, oracle_effects, eval_effect
from m25_tools.exec_units import load_units
from x100t_dev import stock_image

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
NEW_SCOPE = ('boot', 'overlay48', 'overlay4a', 'overlay4b')
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True


def run(out_dir='reports/m25-prov', units_wanted=NEW_SCOPE, limit=None):
    img = stock_image.load('x100t-111')
    az = Analyzer(img)
    units = [u for u in load_units(executable_only=True) if u.name in units_wanted]
    per_unit = {}
    flagged = []
    witnesses = []
    tot_site, tot_eff = Counter(), Counter()
    for u in units:
        stream = []
        for off in range(0, len(u.data) - 3, 4):
            wb = u.data[off:off + 4]
            a = u.address + off
            i = next(MD.disasm(wb, a), None)
            stream.append(i if i is not None else Undec(a, wb))
        funcs, cur = [], []
        for i in stream:
            if not isinstance(i, Undec) and is_fn_start(i) and cur:
                funcs.append(cur)
                cur = [i]
            else:
                cur.append(i)
        if cur:
            funcs.append(cur)
        for fn in funcs:
            if len(fn) <= MAX_FN and not any(isinstance(i, Undec) for i in fn):
                az.summaries[fn[0].address] = az.summarize(fn)
        site_c, eff_c = Counter(), Counter()
        undec_sites = 0
        for n, fn in enumerate(funcs):
            if limit and n >= limit:
                break
            capped = len(fn) > MAX_FN
            blocks = [(None, fn, {r: D.TOP for r in ARGS})] if capped else cfg_blocks(fn, az)
            for _, body, st0 in blocks:
                regs = {} if capped else dict(st0)
                for ins in body:
                    w = int.from_bytes(ins.bytes, 'little')
                    efs, d = oracle_effects(w, ins.address, expand=True)
                    if efs:
                        site_cls = None
                        for ef in efs:
                            cls, val = eval_effect(ef, regs)
                            eff_c[cls] += 1
                            order = {'OVERLAP': 3, 'MAY_OVERLAP': 2, 'UNKNOWN': 1, 'NO_OVERLAP': 0}
                            site_cls = cls if site_cls is None or order[cls] > order[site_cls] else site_cls
                            if cls in ('OVERLAP', 'MAY_OVERLAP'):
                                flagged.append(dict(unit=u.name, pc=hex(ins.address), form=ef[7], cls=cls,
                                                    value=str(val), width=ef[6], undecodable=isinstance(ins, Undec)))
                        site_c[site_cls] += 1
                        if isinstance(ins, Undec):
                            undec_sites += 1
                        if site_cls == 'NO_OVERLAP' and len(witnesses) < 2000:
                            whole = max(e[5] for e in efs) + max(e[6] for e in efs)
                            bef = (efs[0][0], efs[0][1], efs[0][2], efs[0][3], efs[0][4], 0, whole, efs[0][7], efs[0][8])
                            witnesses.append(dict(unit=u.name, pc=hex(ins.address), form=efs[0][7], width=whole,
                                                  footprint=whole, value=str(eval_effect(bef, regs)[1]),
                                                  outcome='NO_OVERLAP'))
                    if isinstance(ins, Undec):
                        regs.clear()
                    elif not capped:
                        az.transfer(ins, regs)
        per_unit[u.name] = dict(address=hex(u.address), bytes=len(u.data), source=u.source, functions=len(funcs),
                                sites=dict(site_c), site_total=sum(site_c.values()),
                                effects=dict(eff_c), effect_total=sum(eff_c.values()),
                                undecodable_sites=undec_sites)
        tot_site.update(site_c)
        tot_eff.update(eff_c)
    summ = dict(schema='m25-scope-extension-census-1', firmware_sha256=FW,
                candidate=dict(start_inclusive='0x4d0000', end_exclusive='0x640000'),
                units=per_unit, site_totals=dict(tot_site), effect_totals=dict(tot_eff),
                definite_overlap_sites=tot_site.get('OVERLAP', 0), may_overlap_sites=tot_site.get('MAY_OVERLAP', 0),
                flagged=flagged[:300], flagged_count=len(flagged),
                note='Census over upstream-executable units outside the M19-M24 scope. Separate population: it does '
                     'NOT change the 645,926 / 4,966,142 M24 census; it adds a new, separately-named population.')
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'scope_extension_census.json').write_text(json.dumps(summ, indent=1))
    with open(out / 'scope_extension_witnesses.jsonl', 'w') as f:
        for w_ in witnesses:
            f.write(json.dumps(w_) + '\n')
    print(json.dumps({k: summ[k] for k in ('site_totals', 'effect_totals', 'definite_overlap_sites',
                                           'may_overlap_sites', 'flagged_count')}, indent=1))
    for k, v in per_unit.items():
        print(k, v['site_total'], v['effect_total'], v['sites'])


if __name__ == '__main__':
    run()
