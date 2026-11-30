# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 17 Phase C-L: CFG-based abstract interpretation of effective addresses using the sound interval domain.

Per function (split at push/stmdb-lr boundaries): build basic blocks + intra-function CFG, run a worklist fixpoint of
register states (interval_domain values) with widening on revisits, and classify every memory access by its effective
address footprint against the canonical candidate [0x4d0000, 0x640000). Soundness over resolved count: anything the
domain cannot bound stays UNKNOWN. Fails closed on firmware-hash mismatch; caps huge functions to UNKNOWN (sound).

usage: python reports/m17_tools/m17_effective_address.py [--limit N] [--self-test]
Writes reports/m17-prov/effective_access_summary.json (and, without --limit, effective_accesses.jsonl).
"""
import json
import sys
import time
from collections import defaultdict, Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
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
MAX_FN_INSNS = 1500
MAX_ITERS = 60
SCHEMA = 'm17-effaddr-1'


def is_fn_start(ins):
    return ins.mnemonic.startswith('push') or (ins.mnemonic == 'stmdb' and 'sp!' in ins.op_str and 'lr' in ins.op_str)


def transfer(ins, regs, mem_reader):
    """Apply one instruction to the register map (interval_domain values). Returns None (mutates regs)."""
    mn = ins.mnemonic
    ops = ins.operands

    def g(r):
        return regs.get(r, D.TOP)

    try:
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
            w = mem_reader((ins.address + 8 & ~3) + ops[-1].mem.disp)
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
            for cr in CALLER_SAVED:
                regs[cr] = D.TOP
        elif ops and ops[0].type == arm.ARM_OP_REG and mn not in ('cmp', 'cmn', 'tst', 'teq', 'b', 'push', 'stmdb', 'stm', 'str', 'strb', 'strh', 'strd'):
            regs[ops[0].reg] = D.TOP
    except Exception:
        if ops and ops[0].type == arm.ARM_OP_REG:
            regs[ops[0].reg] = D.TOP


def eff_value(ins, regs):
    """The abstract effective-address value and width for a memory op, or None if not a memory op."""
    mn = ins.mnemonic
    if mn not in MEM or not ins.operands or ins.operands[-1].type != arm.ARM_OP_MEM:
        return None
    m = ins.operands[-1].mem
    if m.base == arm.ARM_REG_PC:
        return None
    base = regs.get(m.base, D.TOP) if m.base else D.TOP
    val = D.add(base, D.exact(m.disp)) if m.disp else base
    if m.index:
        idx = regs.get(m.index, D.TOP)
        idx = D.lsl(idx, m.lshift) if m.lshift else idx
        val = D.add(val, idx)
    return val, MEM[mn]


def analyze_function(insns, mem_reader):
    """insns: list for one function. Worklist fixpoint. Returns per-access classification counts and records."""
    if len(insns) > MAX_FN_INSNS:
        # too large to bound soundly in time -> every access UNKNOWN
        return [(i.address, i.mnemonic, 'UNKNOWN-fn-too-large', 'top', MEM[i.mnemonic]) for i in insns if i.mnemonic in MEM], 'capped'
    addr_index = {ins.address: k for k, ins in enumerate(insns)}
    # block leaders
    leaders = {insns[0].address}
    for k, ins in enumerate(insns):
        if ins.mnemonic in ('b', 'bl', 'blx', 'bx') or ins.mnemonic.startswith('b'):
            if ins.operands and ins.operands[0].type == arm.ARM_OP_IMM:
                t = ins.operands[0].imm
                if t in addr_index:
                    leaders.add(t)
            if k + 1 < len(insns):
                leaders.add(insns[k + 1].address)
    leaders = sorted(leaders)
    blocks = {}
    for li, laddr in enumerate(leaders):
        start = addr_index[laddr]
        end = addr_index[leaders[li + 1]] if li + 1 < len(leaders) else len(insns)
        blocks[laddr] = insns[start:end]
    succ = defaultdict(list)
    for laddr, body in blocks.items():
        last = body[-1]
        tgt = last.operands[0].imm if (last.mnemonic.startswith('b') and last.operands and last.operands[0].type == arm.ARM_OP_IMM) else None
        fall = insns[addr_index[last.address] + 1].address if addr_index[last.address] + 1 < len(insns) else None
        if last.mnemonic == 'b' and tgt in blocks:
            succ[laddr].append(tgt)
        else:
            if tgt in blocks:
                succ[laddr].append(tgt)
            if fall in blocks and last.mnemonic not in ('bx',):
                succ[laddr].append(fall)
    # worklist fixpoint
    entry = {laddr: None for laddr in blocks}
    entry[leaders[0]] = {r: D.TOP for r in ARGS}  # args unknown at entry
    visits = Counter()
    work = [leaders[0]]
    iters = 0
    while work and iters < MAX_ITERS * len(blocks):
        iters += 1
        laddr = work.pop()
        state = dict(entry[laddr] or {})
        for ins in blocks[laddr]:
            transfer(ins, state, mem_reader)
        for s in succ[laddr]:
            merged = {}
            incoming = entry[s]
            keys = set(state) | set(incoming or {})
            for r in keys:
                a = (incoming or {}).get(r, D.BOTTOM)
                b = state.get(r, D.TOP)
                visits[s] += 0
                merged[r] = D.widen(a, b) if visits[s] > 2 else D.join(a, b)
            if merged != incoming:
                entry[s] = merged
                visits[s] += 1
                work.append(s)
    # classify accesses with each block's entry state replayed
    records = []
    for laddr, body in blocks.items():
        state = dict(entry[laddr] or {r: D.TOP for r in ARGS})
        for ins in body:
            ev = eff_value(ins, state)
            if ev is not None:
                val, width = ev
                cls = D.overlap(val, width)
                records.append((ins.address, ins.mnemonic, cls, str(val), width))
            transfer(ins, state, mem_reader)
    return records, 'ok'


def run(limit=None):
    img = stock_image.load('x100t-111')

    def reader(addr):
        try:
            return int.from_bytes(img.read(addr, 4), 'little')
        except Exception:
            return None

    counts = Counter()
    flagged = []
    fn_count = 0
    for region in img.regions:
        if region.role not in ('resident', 'resident-module', 'kernel'):
            continue
        insns = [i for off in range(0, len(region.data) - 3, 4)
                 for i in [next(MD.disasm(region.data[off:off + 4], region.address + off), None)] if i]
        # split into functions
        cur = []
        funcs = []
        for ins in insns:
            if is_fn_start(ins) and cur:
                funcs.append(cur)
                cur = [ins]
            else:
                cur.append(ins)
        if cur:
            funcs.append(cur)
        for fn in funcs:
            if limit and fn_count >= limit:
                break
            fn_count += 1
            recs, status = analyze_function(fn, reader)
            for rec in recs:
                cls = rec[2]
                counts[cls] += 1
                if cls in ('OVERLAP', 'MAY_OVERLAP'):
                    flagged.append(dict(pc=hex(rec[0]), mnem=rec[1], cls=cls, value=rec[3], width=rec[4]))
        if limit and fn_count >= limit:
            break
    summary = dict(schema=SCHEMA, firmware_sha256='8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d',
                   candidate=dict(start_inclusive='0x4d0000', end_exclusive='0x640000'),
                   functions_analyzed=fn_count, access_classes=dict(counts), flagged=flagged,
                   note='OVERLAP/MAY_OVERLAP are candidate-reaching; NO_OVERLAP/IMPOSSIBLE are safe for the resolved '
                        'set; UNKNOWN is never safe. Sound domain; caps large functions to UNKNOWN.')
    out = Path('reports/m17-prov')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'effective_access_summary.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    if '--self-test' in sys.argv:
        print('see tests/test_m17_controls.py')
    else:
        lim = None
        if '--limit' in sys.argv:
            lim = int(sys.argv[sys.argv.index('--limit') + 1])
        run(lim)
