# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 2: the ONE controlled recount, run as a paired census.

A (control): the exact v1 pipeline used by M21-M25 (reports/m21_tools/effect_census.py helpers + v1 oracle +
   v1 CFG). It must reproduce the recorded M24 main census (645,926 sites / 4,966,142 effects / 0 / 3 / ...)
   and the M25 boot+overlay census (559,940 sites, 1 MAY).
B (v2):      oracle v2 (reports/m26_tools/oracle_v2.py) + CFG v2:
   * a leader after every control transfer, not only after immediate branches;
   * no fall-through edge after an UNCONDITIONAL return or register transfer of control
     (pop/ldm with pc, bx, mov pc, ldr pc, b with immediate);
   * conditional forms keep their fall-through.
   Blocks without predecessors start with every register TOP (as in v1).

Both runs see the same instruction streams, function splits and call summaries. Every candidate-relevant site
gets its class under A and under B; the transition matrix and every changed site are written out, so each
count change has a record-level reason. Writes reports/m26-prov/recount_*. Fails closed on firmware hash.
Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE.parent / 'm17_tools', HERE.parent / 'm19_tools', HERE.parent):
    sys.path.insert(0, str(p))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
import interval_domain as D
from m19_effective_address import Analyzer, is_fn_start, MAX_FN, ARGS
from m21_tools.effect_census import Undec, cfg_blocks, oracle_effects, eval_effect, REG
from m26_tools import oracle_v2 as V
from m26_tools.transfer_v2 import transfer_v2, summarize_v2
from m25_tools.exec_units import load_units
from x100t_dev import stock_image

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
ORDER = {'OVERLAP': 3, 'MAY_OVERLAP': 2, 'UNKNOWN': 1, 'NO_OVERLAP': 0}


def _unconditional(i):
    return getattr(i, 'cc', arm.ARM_CC_AL) in (arm.ARM_CC_AL, arm.ARM_CC_INVALID)


def _transfer_kind(i):
    """'branch_imm', 'stop' (return / register control transfer), or None."""
    if isinstance(i, Undec):
        return None
    mn, ops = i.mnemonic, i.operands
    if mn.startswith('b') and not mn.startswith(('bl', 'bic', 'bfc', 'bfi', 'bkpt')) and ops and ops[0].type == arm.ARM_OP_IMM:
        return 'branch_imm'
    if mn.startswith('bl') and not mn.startswith(('bls', 'blt', 'ble', 'blo')):
        return None                                        # calls return
    if mn.startswith('bx'):
        return 'stop'
    if mn.startswith(('pop', 'ldm')) and 'pc' in i.op_str:
        return 'stop'
    if ops and ops[0].type == arm.ARM_OP_REG and ops[0].reg == arm.ARM_REG_PC and mn.startswith(('mov', 'ldr', 'add', 'sub')):
        return 'stop'
    return None


def cfg_blocks_v2(insns, az, transfer=None):
    addr_index = {ins.address: k for k, ins in enumerate(insns)}
    leaders = {insns[0].address}
    for k, ins in enumerate(insns):
        kind = _transfer_kind(ins)
        if kind == 'branch_imm' and ins.operands[0].imm in addr_index:
            leaders.add(ins.operands[0].imm)
        if kind and k + 1 < len(insns):
            leaders.add(insns[k + 1].address)
    leaders = sorted(leaders)
    blocks = {}
    for li, la in enumerate(leaders):
        st = addr_index[la]
        en = addr_index[leaders[li + 1]] if li + 1 < len(leaders) else len(insns)
        blocks[la] = insns[st:en]
    succ = defaultdict(list)
    for la, body in blocks.items():
        last = body[-1]
        kind = _transfer_kind(last)
        nxt_i = addr_index[last.address] + 1
        nxt = insns[nxt_i].address if nxt_i < len(insns) else None
        if kind == 'branch_imm':
            t = last.operands[0].imm
            if t in blocks:
                succ[la].append(t)
            if not _unconditional(last) and nxt in blocks:
                succ[la].append(nxt)
        elif kind == 'stop':
            if not _unconditional(last) and nxt in blocks:
                succ[la].append(nxt)
        elif nxt in blocks:
            succ[la].append(nxt)
    entry = {la: None for la in blocks}
    entry[leaders[0]] = {r: D.TOP for r in ARGS}
    visits, work, it = Counter(), [leaders[0]], 0

    def step(ins, state):
        if isinstance(ins, Undec):
            state.clear()
        elif transfer is not None:
            transfer(az, ins, state)
        else:
            az.transfer(ins, state)
    while work and it < 60 * len(blocks):
        it += 1
        la = work.pop()
        state = dict(entry[la] or {})
        for ins in blocks[la]:
            step(ins, state)
        for sb in succ[la]:
            inc, merged = entry[sb], {}
            for r in set(state) | set(inc or {}):
                a, b = (inc or {}).get(r, D.BOTTOM), state.get(r, D.TOP)
                merged[r] = D.widen(a, b) if visits[sb] > 2 else D.join(a, b)
            if merged != inc:
                entry[sb] = merged
                visits[sb] += 1
                work.append(sb)
    return [(la, blocks[la], entry[la] or {r: D.TOP for r in ARGS}) for la in blocks]


def functions_of(stream):
    funcs, cur = [], []
    for i in stream:
        if not isinstance(i, Undec) and is_fn_start(i) and cur:
            funcs.append(cur)
            cur = [i]
        else:
            cur.append(i)
    if cur:
        funcs.append(cur)
    return funcs


def stream_of(address, data):
    out = []
    for off in range(0, len(data) - 3, 4):
        wb = data[off:off + 4]
        a = address + off
        i = next(MD.disasm(wb, a), None)
        out.append(i if i is not None else Undec(a, wb))
    return out


def census(funcs, az, version):
    """Per-site class and effect counts. version 'A' = v1 pipeline, 'B' = v2."""
    sites, eff_tot = {}, Counter()
    for fn in funcs:
        capped = len(fn) > MAX_FN
        if version == 'A':
            blocks = [(None, fn, {r: D.TOP for r in ARGS})] if capped else cfg_blocks(fn, az)
        else:
            blocks = [(None, fn, {r: D.TOP for r in ARGS})] if capped else cfg_blocks_v2(fn, az, transfer_v2)
        for _, body, st0 in blocks:
            regs = {} if capped else dict(st0)
            for ins in body:
                w = int.from_bytes(ins.bytes, 'little')
                if version == 'A':
                    efs, _ = oracle_effects(w, ins.address, expand=True)
                    classes = [eval_effect(ef, regs)[0] for ef in efs] if efs else []
                    form = efs[0][7] if efs else None
                else:
                    status, efs, form = V.decode(w, ins.address)
                    classes = [V.evaluate(e, regs, REG)[0] for e in efs] if status == 'memory' else []
                if classes:
                    site = max(classes, key=ORDER.get)
                    if ins.address in sites:          # a word can sit in two overlapping streams only by error
                        raise RuntimeError('site %#x counted twice' % ins.address)
                    sites[ins.address] = (site, len(classes), form, isinstance(ins, Undec))
                    eff_tot.update(classes)
                if isinstance(ins, Undec):
                    regs.clear()
                elif not capped:
                    (az.transfer(ins, regs) if version == 'A' else transfer_v2(az, ins, regs))
    return sites, eff_tot


def run(out_dir='reports/m26-prov'):
    img = stock_image.load('x100t-111')
    _, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'
    pops = {
        'main': [(r.address, r.data) for r in img.regions if r.role in ('resident', 'resident-module', 'kernel')],
        'boot_overlays': [(u.address, u.data) for u in load_units() if u.name in ('boot', 'overlay48', 'overlay4a', 'overlay4b')],
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, regions in pops.items():
        funcs = []
        for a, d in regions:
            funcs.extend(functions_of(stream_of(a, d)))
        azA, azB = Analyzer(img), Analyzer(img)
        for fn in funcs:
            if len(fn) <= MAX_FN and not any(isinstance(i, Undec) for i in fn):
                azA.summaries[fn[0].address] = azA.summarize(fn)
                azB.summaries[fn[0].address] = summarize_v2(azB, fn)
        A, effA = census(funcs, azA, 'A')
        B, effB = census(funcs, azB, 'B')
        trans = Counter()
        changed = []
        for addr in sorted(set(A) | set(B)):
            a = A.get(addr)
            b = B.get(addr)
            ka = a[0] if a else 'NOT_A_SITE'
            kb = b[0] if b else 'NOT_A_SITE'
            trans[(ka, kb)] += 1
            if ka != kb or (a and b and a[1] != b[1]):
                changed.append(dict(addr=hex(addr), v1=ka, v2=kb, v1_effects=a[1] if a else 0,
                                    v2_effects=b[1] if b else 0, v1_form=a[2] if a else None,
                                    v2_form=b[2] if b else None, undecodable=(a or b)[3]))
        with open(out / ('recount_%s_changes.jsonl' % name), 'w') as f:
            for c in changed:
                f.write(json.dumps(c) + '\n')
        siteA, siteB = Counter(v[0] for v in A.values()), Counter(v[0] for v in B.values())
        report[name] = dict(
            v1=dict(sites=len(A), site_classes=dict(siteA), effects=sum(effA.values()), effect_classes=dict(effA)),
            v2=dict(sites=len(B), site_classes=dict(siteB), effects=sum(effB.values()), effect_classes=dict(effB)),
            transitions={'%s->%s' % k: v for k, v in sorted(trans.items())},
            changed_sites=len(changed),
            may_v1=sorted(hex(a) for a, v in A.items() if v[0] == 'MAY_OVERLAP'),
            may_v2=sorted(hex(a) for a, v in B.items() if v[0] == 'MAY_OVERLAP'),
            definite_v1=sorted(hex(a) for a, v in A.items() if v[0] == 'OVERLAP'),
            definite_v2=sorted(hex(a) for a, v in B.items() if v[0] == 'OVERLAP'))
        print(name, json.dumps({k: report[name][k] for k in ('v1', 'v2', 'changed_sites', 'may_v1', 'may_v2',
                                                             'definite_v1', 'definite_v2')}, indent=1))
    (out / 'recount_summary.json').write_text(json.dumps(dict(schema='m26-paired-recount-1', firmware_sha256=FW,
                                                              populations=report), indent=1))


if __name__ == '__main__':
    run()
