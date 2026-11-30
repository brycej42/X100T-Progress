# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 Gate G: effective-address analysis over the RECONCILED census (all 645,926 candidate-relevant accesses).

Reuses the M19 sound CFG abstract interpreter (interval domain, worklist+widening, transfer rules), but the
memory EFFECT of each instruction is taken from the independent encoding-level oracle instead of the M19
mnemonic dict. This covers the 357,570 memory instructions M19's census never enumerated (LDM/STM/PUSH/POP,
coprocessor, LDRD/STRD, signed, register-offset, and data-as-code forms), classifying each for candidate
overlap over its full byte footprint.

Writes reports/m20-prov/effective_address_m20.json and witness_results.jsonl (NO_OVERLAP witnesses).
Overlap uses the full footprint [base, base+W_total-1] with 32-bit modular behavior (interval_domain.overlap).
Fails closed on firmware hash. Offline only. No camera.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent / 'm18_tools'))
sys.path.insert(0, str(HERE.parent / 'm19_tools'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
import interval_domain as D
from m19_effective_address import Analyzer, cfg_fixpoint, is_fn_start, MAX_FN, ARGS
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL, BLOCK, BASE_SP
from x100t_dev import stock_image

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
# map ARM register number (oracle encoding field) to capstone ARM_REG_* used as dict keys in regs
REG = {i: getattr(arm, f'ARM_REG_R{i}') for i in range(13)}
REG[13] = arm.ARM_REG_SP
REG[14] = arm.ARM_REG_LR
REG[15] = arm.ARM_REG_PC


def oracle_eff(ins, regs):
    """Compute (abstract_effective_value, total_footprint_bytes) from the ORACLE's decode, or None."""
    w = int.from_bytes(ins.bytes, 'little')
    d = O.decode_a32(w, addr=ins.address)
    if not d.is_memory or not d.effects:
        return None
    e = d.effects[0]
    if e.addr_mode == LITERAL or e.base_kind == 'base_pc':
        return None   # PC-literal: not a candidate-relevant RAM access (consistent with M19 basis)
    base_key = REG.get(e.base_reg, None)
    base = regs.get(base_key, D.TOP) if base_key is not None else D.TOP
    val = base
    if e.addr_mode != 'post_index':      # post-index: access at base, offset/index applied afterwards
        if e.imm_offset:
            val = D.add(val, D.exact(e.imm_offset))
        if e.index_reg is not None:
            idx = regs.get(REG.get(e.index_reg), D.TOP)
            val = D.add(val, D.lsl(idx, e.shift_amount) if e.shift_amount else idx)
    total = e.width * e.transfer_count     # full conservative footprint (block = count*4)
    return val, total, d.form, e


def run(limit=None, out_dir='reports/m20-prov'):
    img = stock_image.load('x100t-111')
    directory, source = stock_image.SOURCES['x100t-111']
    assert hashlib.sha256((stock_image.ROOT / source).read_bytes()).hexdigest() == FW, 'hash mismatch'
    az = Analyzer(img)
    # function split (identical to M19)
    funcs = []
    for region in img.regions:
        if region.role not in ('resident', 'resident-module', 'kernel'):
            continue
        insns = [i for off in range(0, len(region.data) - 3, 4)
                 for i in [next(MD.disasm(region.data[off:off + 4], region.address + off), None)] if i]
        cur = []
        for ins in insns:
            if is_fn_start(ins) and cur:
                funcs.append(cur); cur = [ins]
            else:
                cur.append(ins)
        if cur:
            funcs.append(cur)
    for fn in funcs:
        if len(fn) <= MAX_FN:
            az.summaries[fn[0].address] = az.summarize(fn)

    counts = Counter()
    by_form = Counter()
    reasons = Counter()
    witnesses = []
    flagged = []
    fn_count = 0
    for fn in funcs:
        if limit and fn_count >= limit:
            break
        fn_count += 1
        if len(fn) > MAX_FN:
            for ins in fn:
                ev = oracle_eff(ins, {})     # empty regs -> base TOP -> UNKNOWN (sound for capped fns)
                if ev is not None:
                    counts['UNKNOWN'] += 1
                    reasons['BUDGET_EXHAUSTED_fn_too_large'] += 1
                    by_form[ev[2]] += 1
            continue
        for laddr, body, state0 in cfg_fixpoint(fn, az):
            regs = dict(state0)
            for ins in body:
                ev = oracle_eff(ins, regs)
                if ev is not None:
                    val, total, form, e = ev
                    cls = D.overlap(val, total)
                    counts[cls] += 1
                    by_form[form] += 1
                    if cls == 'NO_OVERLAP' and len(witnesses) < 2000:
                        witnesses.append(dict(
                            access_id=hashlib.sha256(f'{FW}|A32|{fn[0].address:#x}|{ins.address:#x}|{form}|{total}'.encode()).hexdigest()[:16],
                            pc=hex(ins.address), fn=hex(fn[0].address), form=form, kind=e.kind,
                            width=e.width, count=e.transfer_count, footprint=total, value=str(val),
                            outcome='NO_OVERLAP', candidate=['0x4d0000', '0x640000']))
                    elif cls in ('MAY_OVERLAP', 'OVERLAP'):
                        flagged.append(dict(pc=hex(ins.address), fn=hex(fn[0].address), form=form, cls=cls,
                                            value=str(val), footprint=total, kind=e.kind))
                    elif cls == 'UNKNOWN':
                        reasons['BASE_TOP' if val == D.TOP else 'INDEX_OR_ARITH_TOP'] += 1
                az.transfer(ins, regs)

    total = sum(counts.values())
    summary = dict(schema='m20-effaddr-1', firmware_sha256=FW,
                   candidate=dict(start_inclusive='0x4d0000', end_exclusive='0x640000'),
                   population_basis='ALL oracle-identified candidate-relevant memory effects (reconciled census)',
                   functions=fn_count, total=total, classes=dict(counts),
                   definite_overlap=counts.get('OVERLAP', 0), may_overlap=counts.get('MAY_OVERLAP', 0),
                   unknown_reasons=dict(reasons), by_form=dict(by_form.most_common(30)),
                   flagged=flagged[:200], flagged_count=len(flagged))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'effective_address_m20.json').write_text(json.dumps(summary, indent=1))
    with open(out / 'witness_results.jsonl', 'w') as f:
        for wt in witnesses:
            f.write(json.dumps(wt) + '\n')
    print(json.dumps({k: summary[k] for k in ('total', 'classes', 'definite_overlap', 'may_overlap')}, indent=1))
    print('by_form:', json.dumps(dict(by_form.most_common(10))))
    print('flagged_count:', len(flagged))


if __name__ == '__main__':
    lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    run(lim)
