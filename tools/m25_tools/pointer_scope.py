# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 3: candidate-pointer construction scan + bounded intraprocedural taint exploration.

SCAN (over every upstream-executable unit, bytes hash-verified by exec_units.load_units):
  a linear constant tracker per function (reset at push/stmdb-lr starts and undecodable words) follows
  mov/mvn #imm (rotated immediates), movw/movt, register copies, add/sub/orr/eor/bic #imm, and PC-relative
  literal loads. Any instruction that leaves a register holding a value in [0x4D0000, 0x640000) is a
  CONSTRUCTION SITE.

EXPLORE (per site): a bounded worklist over (pc, tainted-register-set) following BOTH edges of conditional
branches. Taint propagates through instructions that read a tainted register and write a register
(copies, arithmetic, masks); unconditional writes kill. Conditional non-branch instructions never kill.
Recorded events:
  DEREFERENCED       tainted register used as a memory base or index   (would be a candidate access)
  STORED             tainted register stored to memory or pushed        (escape)
  PASSED_AS_ARG      tainted r0-r3 at bl/blx                            (escape)
  RETURNED           tainted r0 at a return                             (escape)
  UNRESOLVED_CONTROL indirect branch / pc write                         (path not followed)
  STEP_LIMIT         exploration bound hit                              (not exhausted)
  COMPARED, MASKED   non-escaping uses
Classification per site:
  CANDIDATE_POINTER_DEREFERENCED     any DEREFERENCED
  UNRESOLVED_ESCAPE                  any STORED/PASSED_AS_ARG/RETURNED/UNRESOLVED_CONTROL/STEP_LIMIT
  PROVEN_NON_POINTER_INTRAPROCEDURAL only COMPARED/MASKED/dead on every explored path

SCOPE: this is an INTRAPROCEDURAL proof bounded by the exploration limit. It does not analyse callees,
memory round trips, or other functions' constructions of the same value, and it does not cover values
loaded from mutable memory. Offline only. No camera.
"""
import json
import sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm19_tools'))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
sys.path.insert(0, 'src')
import capstone
from capstone import arm
from m25_tools.exec_units import load_units

CL, CH = 0x4D0000, 0x640000
STEP_LIMIT = 600
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True
R = arm
ARGREGS = {R.ARM_REG_R0, R.ARM_REG_R1, R.ARM_REG_R2, R.ARM_REG_R3}
CALLER_SAVED = ARGREGS | {R.ARM_REG_R12, R.ARM_REG_LR}


def in_cand(v):
    return v is not None and CL <= v < CH


class Image:
    def __init__(self, units):
        self.units = units
        self.cache = {}

    def unit_of(self, a):
        for u in self.units:
            if u.address <= a < u.address + len(u.data) - 3:
                return u
        return None

    def ins(self, a):
        if a in self.cache:
            return self.cache[a]
        u = self.unit_of(a)
        i = None
        if u is not None:
            i = next(MD.disasm(u.data[a - u.address:a - u.address + 4], a), None)
        self.cache[a] = i
        return i

    def word(self, a):
        u = self.unit_of(a)
        if u is None:
            return None
        return int.from_bytes(u.data[a - u.address:a - u.address + 4], 'little')


def is_fn_start(i):
    return i.mnemonic.startswith('push') or (i.mnemonic.startswith('stmdb') and 'sp!' in i.op_str and 'lr' in i.op_str)


def conditional(i):
    return i.cc not in (R.ARM_CC_AL, R.ARM_CC_INVALID)


def ror32(v, s):
    s &= 31
    return ((v >> s) | (v << (32 - s))) & 0xFFFFFFFF


def scan_constructions(img):
    """Linear constant tracker. Returns list of (addr, reg, value, how)."""
    sites = []
    for u in img.units:
        consts = {}
        d = u.data
        for off in range(0, len(d) - 3, 4):
            a = u.address + off
            i = next(MD.disasm(d[off:off + 4], a), None)
            if i is None:
                consts.clear()
                continue
            if is_fn_start(i):
                consts.clear()
            mn, ops = i.mnemonic, i.operands
            base_mn = mn.rstrip('s') if mn not in ('mvns',) else 'mvn'
            new = None
            how = None
            dst = ops[0].reg if ops and ops[0].type == R.ARM_OP_REG else None
            try:
                if mn.startswith('movw') and len(ops) == 2 and ops[1].type == R.ARM_OP_IMM:
                    new, how = ops[1].imm & 0xFFFF, 'movw'
                elif mn.startswith('movt') and len(ops) == 2 and ops[1].type == R.ARM_OP_IMM:
                    if dst in consts:
                        new, how = (consts[dst] & 0xFFFF) | ((ops[1].imm & 0xFFFF) << 16), 'movw+movt'
                elif mn in ('mov', 'movs') or (mn.startswith('mov') and len(mn) == 5 and not mn.startswith(('movw', 'movt'))):
                    if len(ops) == 2 and ops[1].type == R.ARM_OP_IMM:
                        new, how = ops[1].imm & 0xFFFFFFFF, 'mov#imm'
                    elif len(ops) == 2 and ops[1].type == R.ARM_OP_REG and ops[1].reg in consts and not ops[1].shift.type:
                        new, how = consts[ops[1].reg], 'mov-copy'
                elif mn.startswith('mvn') and len(ops) == 2 and ops[1].type == R.ARM_OP_IMM:
                    new, how = (~ops[1].imm) & 0xFFFFFFFF, 'mvn#imm'
                elif mn[:3] in ('add', 'sub', 'orr', 'eor', 'bic') and len(ops) == 3 and ops[1].type == R.ARM_OP_REG \
                        and ops[2].type == R.ARM_OP_IMM and ops[1].reg in consts:
                    x, k = consts[ops[1].reg], ops[2].imm & 0xFFFFFFFF
                    op = mn[:3]
                    new = {'add': (x + k), 'sub': (x - k), 'orr': x | k, 'eor': x ^ k, 'bic': x & ~k}[op] & 0xFFFFFFFF
                    how = op + '#imm'
                elif mn.startswith('ldr') and mn in ('ldr',) + tuple('ldr' + c for c in ('eq', 'ne', 'cs', 'cc', 'mi', 'pl', 'vs', 'vc', 'hi', 'ls', 'ge', 'lt', 'gt', 'le')) \
                        and len(ops) == 2 and ops[1].type == R.ARM_OP_MEM and ops[1].mem.base == R.ARM_REG_PC \
                        and not ops[1].mem.index:
                    tgt = ((a + 8) & ~3) + ops[1].mem.disp
                    new, how = img.word(tgt), 'ldr-literal'
            except Exception:
                new = None
            if mn in ('bl', 'blx'):
                for rr in CALLER_SAVED:
                    consts.pop(rr, None)
                continue
            if dst is not None:
                if new is not None and not conditional(i):
                    consts[dst] = new
                    if in_cand(new):
                        sites.append((a, dst, new, how, u.name))
                elif new is not None and conditional(i):
                    consts.pop(dst, None)                     # value uncertain on the not-taken path
                    if in_cand(new):
                        sites.append((a, dst, new, how + '(conditional)', u.name))
                else:
                    try:
                        _, wr = i.regs_access()
                        for rr in wr:
                            consts.pop(rr, None)
                    except Exception:
                        consts.pop(dst, None)
    return sites


def explore(img, start_pc, reg):
    events = Counter()
    first = {}
    seen = set()
    work = deque([(start_pc, frozenset([reg]))])
    steps = 0
    while work:
        pc, taint = work.popleft()
        if not taint:
            events['DEAD'] += 1
            continue
        key = (pc, taint)
        if key in seen:
            continue
        seen.add(key)
        steps += 1
        if steps > STEP_LIMIT:
            events['STEP_LIMIT'] += 1
            break
        i = img.ins(pc)
        if i is None:
            events['UNRESOLVED_CONTROL'] += 1
            first.setdefault('UNRESOLVED_CONTROL', hex(pc))
            continue
        mn, ops = i.mnemonic, i.operands
        try:
            rd_, wr_ = i.regs_access()
            reads, writes = set(rd_), set(wr_)
        except Exception:
            reads, writes = set(), set()

        def ev(name):
            events[name] += 1
            first.setdefault(name, '%#x: %s %s' % (pc, mn, i.op_str))

        # memory uses
        for o in ops:
            if o.type == R.ARM_OP_MEM and (o.mem.base in taint or o.mem.index in taint):
                ev('DEREFERENCED')
        if (mn.startswith(('ldm', 'stm', 'pop', 'push', 'vldm', 'vstm'))) and ops and ops[0].type == R.ARM_OP_REG \
                and ops[0].reg in taint and not mn.startswith(('push', 'pop')):
            ev('DEREFERENCED')
        if mn.startswith(('str', 'stm', 'push')):
            vals = [o.reg for o in ops if o.type == R.ARM_OP_REG]
            if mn.startswith('str'):
                vals = vals[:2] if mn.startswith('strd') else vals[:1]
            elif mn.startswith('stm'):
                vals = vals[1:]
            if any(v in taint for v in vals):
                ev('STORED')
        if mn.startswith(('cmp', 'cmn', 'tst', 'teq')) and reads & taint:
            ev('COMPARED')
        # control flow
        is_call = mn.startswith(('bl', 'blx')) and not mn.startswith(('bls', 'blt', 'ble', 'blo'))
        if is_call:
            if taint & ARGREGS:
                ev('PASSED_AS_ARG')
            nt = frozenset(taint - CALLER_SAVED)
            work.append((pc + 4, nt))
            continue
        returns = (mn.startswith('bx') and ops and ops[0].type == R.ARM_OP_REG and ops[0].reg == R.ARM_REG_LR) or \
                  (mn.startswith(('pop', 'ldm')) and 'pc' in i.op_str)
        if returns:
            if R.ARM_REG_R0 in taint:
                ev('RETURNED')
            if conditional(i):
                work.append((pc + 4, taint))
            continue
        if mn.startswith('b') and not mn.startswith(('bic', 'bfc', 'bfi', 'bkpt')) and ops and ops[0].type == R.ARM_OP_IMM:
            work.append((ops[0].imm, taint))
            if conditional(i):
                work.append((pc + 4, taint))
            continue
        if (mn.startswith('bx') or mn.startswith('blx')) or R.ARM_REG_PC in writes:
            ev('UNRESOLVED_CONTROL')
            continue
        # data flow
        nt = set(taint)
        if writes:
            if reads & taint:
                if mn.startswith(('and', 'bic', 'ubfx', 'uxt')):
                    ev('MASKED')
                for w in writes:
                    if w not in (R.ARM_REG_PC,):
                        nt.add(w)
            elif not conditional(i):
                for w in writes:
                    nt.discard(w)
            # loads overwrite their destination with memory contents (not the constant)
            if mn.startswith(('ldr', 'ldm', 'pop')) and not conditional(i):
                if ops and ops[0].type == R.ARM_OP_REG and mn.startswith('ldr'):
                    nt.discard(ops[0].reg)
        work.append((pc + 4, frozenset(nt)))
    if events.get('DEREFERENCED'):
        cls = 'CANDIDATE_POINTER_DEREFERENCED'
    elif any(events.get(k) for k in ('STORED', 'PASSED_AS_ARG', 'RETURNED', 'UNRESOLVED_CONTROL', 'STEP_LIMIT')):
        cls = 'UNRESOLVED_ESCAPE'
    else:
        cls = 'PROVEN_NON_POINTER_INTRAPROCEDURAL'
    return cls, dict(events), first, steps


def run(out_dir='reports/m25-prov'):
    units = load_units(executable_only=True)
    img = Image(units)
    sites = scan_constructions(img)
    recs = []
    for a, reg, val, how, uname in sites:
        cls, events, first, steps = explore(img, a + 4, reg)
        recs.append(dict(addr=hex(a), unit=uname, reg=img.ins(a).reg_name(reg) if img.ins(a) else reg,
                         value=hex(val), how=how, classification=cls, events=events, first_event=first,
                         explored_states=steps))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'pointer_scope_sites.jsonl', 'w') as f:
        for r in recs:
            f.write(json.dumps(r) + '\n')
    summ = dict(schema='m25-pointer-scope-1', candidate=[hex(CL), hex(CH)],
                units_scanned=[(u.name, hex(u.address), len(u.data), u.source) for u in units],
                construction_sites=len(recs),
                by_classification=dict(Counter(r['classification'] for r in recs)),
                by_how=dict(Counter(r['how'] for r in recs)),
                by_unit=dict(Counter(r['unit'] for r in recs)),
                step_limit=STEP_LIMIT,
                scope='intraprocedural, bounded; callees, memory round trips and mutable-memory values not analysed')
    (out / 'pointer_scope_summary.json').write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    run()
