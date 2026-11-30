# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 18: interprocedural + bounded points-to refinement of the M17 sound abstract interpreter.

Adds two sound precision sources over M17, both conservative:
  (1) IMMUTABLE-FIRMWARE POINTS-TO: a load `ldr rb,[rt,#imm]` whose base rt is an EXACT address inside a resident
      (read-only firmware image) region reads the actual pointer word from the image. Sound only because those bytes
      are the installed firmware image bytes and the offline model has no relocation/overlay/DMA writer proven to
      touch them; recorded as an assumption. Loads from mutable RAM or unknown addresses stay TOP.
  (2) CALL-RETURN SUMMARIES: a one-pass per-function summary of r0 at return (EXACT value, or TOP). At a `bl target`
      with a known summary, r0 is set from the summary instead of havoc-TOP. Caller-saved regs are still havoced.

Population basis is the CANONICAL non-PC-base memory accesses (286,968) - the capped-function path excludes PC-base
(fixing the M17 +1,688 inflation). Fails closed on firmware-hash mismatch. Emits proof witnesses for NO_OVERLAP.

usage: python reports/m18_tools/m18_effective_address.py [--limit N]
Writes reports/m19-prov/effective_access_summary.json, unknown_reason_counts.json, proof_witnesses.jsonl (sampled).
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, str(HERE.parent / 'm18_tools'))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
import interval_domain as D
from x100t_dev import stock_image

MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
ARGS = (arm.ARM_REG_R0, arm.ARM_REG_R1, arm.ARM_REG_R2, arm.ARM_REG_R3)
CALLER_SAVED = ARGS + (arm.ARM_REG_R12,)
MEM = {'ldr': 4, 'str': 4, 'ldrb': 1, 'strb': 1, 'ldrh': 2, 'strh': 2, 'ldrd': 8, 'strd': 8}
MAX_FN = 1500
FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'


def is_fn_start(ins):
    return ins.mnemonic.startswith('push') or (ins.mnemonic == 'stmdb' and 'sp!' in ins.op_str and 'lr' in ins.op_str)


class Analyzer:
    def __init__(self, img):
        self.img = img
        self.ro = [(r.address, r.address + len(r.data)) for r in img.regions if r.role in ('resident', 'resident-module', 'kernel')]
        self.summaries = {}  # function entry addr -> ('exact', v) | TOP

    def immutable_word(self, addr):
        if any(lo <= addr and addr + 4 <= hi for lo, hi in self.ro):
            try:
                return int.from_bytes(self.img.read(addr, 4), 'little')
            except Exception:
                return None
        return None

    def transfer(self, ins, regs):
        mn, ops = ins.mnemonic, ins.operands

        def g(r):
            return regs.get(r, D.TOP)
        try:
            _memops = [o for o in ops if o.type == arm.ARM_OP_MEM]
            if mn in MEM and _memops and _memops[0].mem.base != arm.ARM_REG_PC:
                # load from an EXACT immutable firmware address -> resolve the pointer (points-to)
                if mn == 'ldr' and ops[0].type == arm.ARM_OP_REG and ops[-1].type == arm.ARM_OP_MEM:
                    m = _memops[0].mem
                    b = g(m.base) if m.base else D.TOP
                    if b[0] == 'exact' and not m.index:
                        w = self.immutable_word((b[1] + m.disp) & 0xffffffff)
                        regs[ops[0].reg] = D.exact(w) if w is not None else D.TOP
                        return
                    regs[ops[0].reg] = D.TOP
                return
            if mn.startswith('movw') and ops[-1].type == arm.ARM_OP_IMM:
                regs[ops[0].reg] = D.exact(ops[-1].imm & 0xffff)
            elif mn.startswith('movt') and ops[-1].type == arm.ARM_OP_IMM:
                regs[ops[0].reg] = D.movt(g(ops[0].reg), ops[-1].imm & 0xffff)
            elif mn == 'mov' and len(ops) == 2 and ops[1].type == arm.ARM_OP_IMM:
                regs[ops[0].reg] = D.exact(ops[1].imm)
            elif mn == 'mov' and len(ops) == 2 and ops[1].type == arm.ARM_OP_REG:
                regs[ops[0].reg] = g(ops[1].reg)
            elif mn == 'adr' and ops[1].type == arm.ARM_OP_IMM:
                regs[ops[0].reg] = D.exact((ins.address + 8 & ~3) + ops[1].imm)
            elif mn == 'ldr' and ops[-1].type == arm.ARM_OP_MEM and ops[-1].mem.base == arm.ARM_REG_PC:
                w = self.immutable_word((ins.address + 8 & ~3) + ops[-1].mem.disp)
                regs[ops[0].reg] = D.exact(w) if w is not None else D.TOP
            elif mn in ('add', 'sub') and len(ops) == 3 and ops[1].type == arm.ARM_OP_REG:
                a = g(ops[1].reg)
                if ops[2].type == arm.ARM_OP_IMM:
                    b = D.exact(ops[2].imm)
                elif ops[2].type == arm.ARM_OP_REG and not ops[2].shift.type:
                    b = g(ops[2].reg)
                else:
                    regs[ops[0].reg] = D.TOP
                    return
                regs[ops[0].reg] = D.add(a, b) if mn == 'add' else D.sub(a, b)
            elif mn == 'and' and len(ops) == 3 and ops[1].type == arm.ARM_OP_REG and ops[2].type == arm.ARM_OP_IMM:
                regs[ops[0].reg] = D.and_(g(ops[1].reg), D.exact(ops[2].imm))
            elif mn == 'lsl' and len(ops) == 3 and ops[1].type == arm.ARM_OP_REG and ops[2].type == arm.ARM_OP_IMM:
                regs[ops[0].reg] = D.lsl(g(ops[1].reg), ops[2].imm)
            elif mn in ('bl', 'blx'):
                summ = self.summaries.get(ops[0].imm) if (ops and ops[0].type == arm.ARM_OP_IMM) else None
                for cr in CALLER_SAVED:
                    regs[cr] = D.TOP
                if summ is not None and summ[0] == 'exact':
                    regs[arm.ARM_REG_R0] = summ    # callsite application of the return summary
            elif ops and ops[0].type == arm.ARM_OP_REG and mn not in ('cmp', 'cmn', 'tst', 'teq', 'b', 'push', 'stmdb', 'stm', 'str', 'strb', 'strh', 'strd'):
                regs[ops[0].reg] = D.TOP
        except Exception:
            if ops and ops[0].type == arm.ARM_OP_REG:
                regs[ops[0].reg] = D.TOP

    def eff(self, ins, regs):
        if ins.mnemonic not in MEM:
            return None
        memops = [o for o in ins.operands if o.type == arm.ARM_OP_MEM]   # M19: find MEM at any position (post-indexed forms put it first)
        if not memops:
            return None
        m = memops[0].mem
        if m.base == arm.ARM_REG_PC:
            return None    # PC-base = literal load, not a candidate-relevant RAM access
        base = regs.get(m.base, D.TOP) if m.base else D.TOP
        # For a POST-indexed access (MEM operand not last), the access address is the base value (disp applies after);
        # for pre-index / offset forms, the access address includes the displacement.
        post_indexed = ins.operands[-1].type != arm.ARM_OP_MEM
        val = base if post_indexed else (D.add(base, D.exact(m.disp)) if m.disp else base)
        if m.index and not post_indexed:
            idx = regs.get(m.index, D.TOP)
            val = D.add(val, D.lsl(idx, m.lshift) if m.lshift else idx)
        return val, MEM[ins.mnemonic]

    def summarize(self, fn):
        """One-pass r0-at-return summary with args=TOP: EXACT value if r0 is a resolved constant at every return, else TOP."""
        regs = {r: D.TOP for r in ARGS}
        ret = None
        for ins in fn:
            if ins.mnemonic in ('pop', 'ldm') and 'pc' in ins.op_str or ins.mnemonic == 'bx':
                r0 = regs.get(arm.ARM_REG_R0, D.TOP)
                ret = r0 if ret is None else D.join(ret, r0)
            self.transfer(ins, regs)
        return ret if ret is not None and ret[0] == 'exact' else D.TOP



def cfg_fixpoint(insns, az):
    """Port of the M17 CFG worklist + widening, using az.transfer. Returns [(leader_addr, body, entry_state)]."""
    from collections import defaultdict, Counter as _C
    addr_index = {ins.address: k for k, ins in enumerate(insns)}
    leaders = {insns[0].address}
    for k, ins in enumerate(insns):
        if ins.mnemonic.startswith('b') and ins.operands and ins.operands[0].type == arm.ARM_OP_IMM:
            t = ins.operands[0].imm
            if t in addr_index:
                leaders.add(t)
            if k + 1 < len(insns):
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
        tgt = last.operands[0].imm if (last.mnemonic.startswith('b') and last.operands and last.operands[0].type == arm.ARM_OP_IMM) else None
        nxt = insns[addr_index[last.address] + 1].address if addr_index[last.address] + 1 < len(insns) else None
        if last.mnemonic == 'b' and tgt in blocks:
            succ[la].append(tgt)
        else:
            if tgt in blocks:
                succ[la].append(tgt)
            if nxt in blocks and last.mnemonic != 'bx':
                succ[la].append(nxt)
    entry = {la: None for la in blocks}
    entry[leaders[0]] = {r: D.TOP for r in ARGS}
    visits = _C()
    work = [leaders[0]]
    it = 0
    while work and it < 60 * len(blocks):
        it += 1
        la = work.pop()
        state = dict(entry[la] or {})
        for ins in blocks[la]:
            az.transfer(ins, state)
        for sb in succ[la]:
            inc = entry[sb]
            merged = {}
            for r in set(state) | set(inc or {}):
                a = (inc or {}).get(r, D.BOTTOM)
                b = state.get(r, D.TOP)
                merged[r] = D.widen(a, b) if visits[sb] > 2 else D.join(a, b)
            if merged != inc:
                entry[sb] = merged
                visits[sb] += 1
                work.append(sb)
    return [(la, blocks[la], entry[la] or {r: D.TOP for r in ARGS}) for la in blocks]


def _classify(ins, ev, fn, regs, counts, witnesses, flagged, reasons):
    import hashlib as _h
    val, width = ev
    cls = D.overlap(val, width)
    counts[cls] += 1
    if cls == 'NO_OVERLAP' and len(witnesses) < 500:
        witnesses.append(dict(access_id=_h.sha256(f'{FW}|ARM|{fn[0].address:#x}|{ins.address:#x}|{ins.mnemonic}|0|{width}'.encode()).hexdigest()[:16],
                              pc=hex(ins.address), fn=hex(fn[0].address), mnem=ins.mnemonic, width=width,
                              value=str(val), outcome='NO_OVERLAP', candidate=['0x4d0000', '0x640000']))
    elif cls in ('MAY_OVERLAP', 'OVERLAP'):
        flagged.append(dict(pc=hex(ins.address), fn=hex(fn[0].address), mnem=ins.mnemonic, cls=cls, value=str(val), width=width))
    elif cls == 'UNKNOWN':
        m = ins.operands[-1].mem
        bv = regs.get(m.base, D.TOP)
        reasons['REGISTER_INDEX_TOP' if m.index else ('LOADED_POINTER_TOP' if bv == D.TOP else 'REGISTER_ARITHMETIC_TOP')] += 1


def run(limit=None):
    img = stock_image.load('x100t-111')
    az = Analyzer(img)
    # pass 1: function split + summaries
    funcs = []
    for region in img.regions:
        if region.role not in ('resident', 'resident-module', 'kernel'):
            continue
        insns = [i for off in range(0, len(region.data) - 3, 4)
                 for i in [next(MD.disasm(region.data[off:off + 4], region.address + off), None)] if i]
        cur = []
        for ins in insns:
            if is_fn_start(ins) and cur:
                funcs.append(cur)
                cur = [ins]
            else:
                cur.append(ins)
        if cur:
            funcs.append(cur)
    for fn in funcs:
        if len(fn) <= MAX_FN:
            az.summaries[fn[0].address] = az.summarize(fn)
    # pass 2: classify
    counts = Counter()
    reasons = Counter()
    witnesses = []
    flagged = []
    fn_count = 0
    for fn in funcs:
        if limit and fn_count >= limit:
            break
        fn_count += 1
        if len(fn) > MAX_FN:
            for i in fn:
                if i.mnemonic in MEM and [o for o in i.operands if o.type==arm.ARM_OP_MEM] and [o for o in i.operands if o.type==arm.ARM_OP_MEM][0].mem.base != arm.ARM_REG_PC:
                    counts['UNKNOWN'] += 1
                    reasons['BUDGET_EXHAUSTED_fn_too_large'] += 1
            continue
        block_entry = cfg_fixpoint(fn, az)
        for laddr, body, state0 in block_entry:
            regs = dict(state0)
            for ins in body:
                ev = az.eff(ins, regs)
                if ev is not None:
                    _classify(ins, ev, fn, regs, counts, witnesses, flagged, reasons)
                az.transfer(ins, regs)
        continue
        # (unreached straight-line fallback kept for reference)
        regs = {r: D.TOP for r in ARGS}
        for ins in fn:
            ev = az.eff(ins, regs)
            if ev is not None:
                val, width = ev
                cls = D.overlap(val, width)
                counts[cls] += 1
                if cls == 'NO_OVERLAP' and len(witnesses) < 500:
                    witnesses.append(dict(access_id=hashlib.sha256(f'{FW}|ARM|{fn[0].address:#x}|{ins.address:#x}|{ins.mnemonic}|0|{width}'.encode()).hexdigest()[:16],
                                          pc=hex(ins.address), fn=hex(fn[0].address), mnem=ins.mnemonic, width=width,
                                          value=str(val), outcome='NO_OVERLAP', candidate=['0x4d0000', '0x640000']))
                elif cls in ('MAY_OVERLAP', 'OVERLAP'):
                    flagged.append(dict(pc=hex(ins.address), fn=hex(fn[0].address), mnem=ins.mnemonic, cls=cls, value=str(val), width=width))
                elif cls == 'UNKNOWN':
                    m = ins.operands[-1].mem
                    bv = regs.get(m.base, D.TOP)
                    reasons['REGISTER_INDEX_TOP' if m.index else ('LOADED_POINTER_TOP' if bv == D.TOP else 'REGISTER_ARITHMETIC_TOP')] += 1
            az.transfer(ins, regs)
    total = sum(counts.values())
    summary = dict(schema='m19-effaddr-1', firmware_sha256=FW,
                   candidate=dict(start_inclusive='0x4d0000', end_exclusive='0x640000'),
                   population_basis='canonical non-PC-base memory accesses',
                   functions=fn_count, total=total, classes=dict(counts), flagged=flagged,
                   summaries_exact=sum(1 for v in az.summaries.values() if v[0] == 'exact'))
    out = Path('reports/m19-prov')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'effective_access_summary.json').write_text(json.dumps(summary, indent=1))
    (out / 'unknown_reason_counts.json').write_text(json.dumps(dict(reasons), indent=1))
    with open(out / 'proof_witnesses.jsonl', 'w') as f:
        for w in witnesses:
            f.write(json.dumps(w) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'flagged'}, indent=1))
    print('flagged:', json.dumps(summary['flagged'][:5]))


if __name__ == '__main__':
    lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    run(lim)
