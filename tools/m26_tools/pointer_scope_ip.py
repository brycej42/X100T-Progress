# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 3: interprocedural, bounded taint exploration for the 160 candidate-range constructions (M25).

Extends reports/m25_tools/pointer_scope.py (whose scan is reused unchanged):
  * DIRECT CALLS: at `bl #imm` with tainted r0-r3, the callee is explored from its entry with those argument
    registers tainted (depth <= MAX_DEPTH). Events inside callees count for the site. If a callee returns a
    tainted r0, r0 is tainted in the caller after the call.
  * STACK SLOTS (byte granular): a store of a tainted register to [sp|fp, #k] taints exactly the bytes written; a
    later load reading any tainted byte re-taints its destination(s). An unconditional untainted store clears
    exactly the bytes it writes.
  * ADDRESS ESCAPE: any register computed (not loaded) from sp, fp or another such register - arithmetic,
    copies, store writeback - is a frame address at an unknown offset. Passing one to a call, storing it or
    returning it while any frame slot holds taint is ADDRESS_ESCAPE (unresolved: the callee could read the
    tainted word through the pointer).
  * WRITEBACK: a written-back base (pre/post-index, push/pop, ldm/stm) takes the taint of the base and index only,
    never of the data. sp slots shift by a statically known sp change (push/pop, add/sub sp,#k, sp writeback);
    an unknown or conditional sp change, or an fp change, while slots on that base hold taint is FRAME_LOST
    (unresolved). A load through a frame-derived register, an indexed frame address or pop/ldm from the frame
    while any slot holds taint is treated as loading taint.
  * Stores of taint to any non-frame address are STORED_GLOBAL (mutable memory: unresolved).
  * Indirect calls with tainted arguments, unresolved control, step/depth limits: unresolved.
  * Returning taint from the construction's own function: RETURNED_TO_CALLER (callers are not analysed).
Classification:
  CANDIDATE_POINTER_DEREFERENCED         any dereference on any explored path (incl. callees)
  UNRESOLVED                             any escape/limit event above
  PROVEN_NON_POINTER_INTERPROCEDURAL     every explored path ends in compare/mask/kill, callees included
Writes reports/m26-prov/pointer_scope_ip_sites.jsonl and pointer_scope_ip_summary.json. Offline only. No camera.
"""
import json
import sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, 'src')
from capstone import arm as R
from m25_tools import pointer_scope as P
from m25_tools.exec_units import load_units

MAX_DEPTH = 4
BUDGET = 4000
ARG = (R.ARM_REG_R0, R.ARM_REG_R1, R.ARM_REG_R2, R.ARM_REG_R3)
CALLER_SAVED = set(ARG) | {R.ARM_REG_R12, R.ARM_REG_LR}
FRAME = (R.ARM_REG_SP, R.ARM_REG_R11)            # sp, fp
# ARM condition codes (capstone): complementary pairs evaluate to opposite results on the same flags.
STATUS = {getattr(R, n) for n in ('ARM_REG_CPSR', 'ARM_REG_APSR', 'ARM_REG_APSR_NZCV', 'ARM_REG_SPSR', 'ARM_REG_FPSCR', 'ARM_REG_FPSCR_NZCV') if hasattr(R, n)}
COMPLEMENT = {R.ARM_CC_EQ: R.ARM_CC_NE, R.ARM_CC_NE: R.ARM_CC_EQ, R.ARM_CC_HS: R.ARM_CC_LO, R.ARM_CC_LO: R.ARM_CC_HS,
              R.ARM_CC_MI: R.ARM_CC_PL, R.ARM_CC_PL: R.ARM_CC_MI, R.ARM_CC_VS: R.ARM_CC_VC, R.ARM_CC_VC: R.ARM_CC_VS,
              R.ARM_CC_HI: R.ARM_CC_LS, R.ARM_CC_LS: R.ARM_CC_HI, R.ARM_CC_GE: R.ARM_CC_LT, R.ARM_CC_LT: R.ARM_CC_GE,
              R.ARM_CC_GT: R.ARM_CC_LE, R.ARM_CC_LE: R.ARM_CC_GT}
UNRESOLVED_EVENTS = ('STORED_GLOBAL', 'STORED_STACK_PUSH', 'ADDRESS_ESCAPE', 'FRAME_LOST', 'PASSED_INDIRECT', 'UNRESOLVED_CONTROL', 'STEP_LIMIT',
                     'DEPTH_LIMIT', 'RETURNED_TO_CALLER')


def access_size(mn):
    """Bytes accessed by a single load/store mnemonic (ldrd/strd: both words)."""
    if mn.startswith(('ldrd', 'strd')):
        return 8
    if mn.startswith(('ldrb', 'strb', 'ldrsb')):
        return 1
    if mn.startswith(('ldrh', 'strh', 'ldrsh')):
        return 2
    return 4


class Explorer:
    def __init__(self, img):
        self.img = img
        self.events = Counter()
        self.first = {}
        self.steps = 0
        self.callees = set()

    def ev(self, name, pc, i):
        self.events[name] += 1
        self.first.setdefault(name, '%#x: %s %s' % (pc, i.mnemonic, i.op_str) if i is not None else hex(pc))

    def explore(self, start, regs, depth):
        """Explore one function from `start` with tainted registers `regs`. Returns True if a tainted r0 is
        returned (for callers).

        Conditional precision (sound): a write of untainted data to register r under condition c is recorded in
        the conditional-kill map until the flags change. A later instruction under the same c reads r as
        untainted (whenever it executes, the earlier write executed too). Kills under c and its complement
        together kill r outright. Any flag-setting instruction or call clears all conditional kills."""
        returned = False
        seen = set()
        work = deque([(start, frozenset(regs), frozenset(), frozenset(), frozenset())])
        while work:
            pc, taint, slots, fptrs, ckills = work.popleft()
            if not taint and not slots:
                continue
            key = (pc, taint, slots, fptrs, ckills)
            if key in seen:
                continue
            seen.add(key)
            self.steps += 1
            if self.steps > BUDGET:
                self.ev('STEP_LIMIT', pc, None)
                return returned
            i = self.img.ins(pc)
            if i is None:
                self.ev('UNRESOLVED_CONTROL', pc, None)
                continue
            mn, ops = i.mnemonic, i.operands
            try:
                rd_, wr_ = i.regs_access()
                reads, writes = set(rd_) - STATUS, set(wr_) - STATUS   # flags carry no pointer values
            except Exception:
                reads, writes = set(), set()
            cond = P.conditional(i)
            t, s, fp = set(taint), set(slots), dict(fptrs)
            ck = {r: set(c) for r, c in ckills}
            tr = {r for r in t if not (cond and i.cc in ck.get(r, ()))}   # taint as seen by this instruction

            def nxt(pc_, t_, s_, fp_, ck_):
                return (pc_, frozenset(t_), frozenset(s_), frozenset(fp_.items()),
                        frozenset((r, frozenset(c)) for r, c in ck_.items() if c))

            mem = [o for o in ops if o.type == R.ARM_OP_MEM]
            for o in mem:
                if o.mem.base in tr or (o.mem.index and o.mem.index in tr):
                    self.ev('DEREFERENCED', pc, i)
            if mn.startswith(('ldm', 'stm')) and ops and ops[0].type == R.ARM_OP_REG and ops[0].reg in tr:
                self.ev('DEREFERENCED', pc, i)
            if mn.startswith('str') and not mn.startswith('strex') and mem:
                m = mem[0].mem
                vals = [ops[0].reg] + ([ops[1].reg] if mn.startswith('strd') and ops[1].type == R.ARM_OP_REG else [])
                size = access_size(mn)
                for k, val in enumerate(vals):
                    at = m.disp + 4 * k
                    frame_bytes = {(m.base, at + b) for b in range(min(size, 4))} if m.base in FRAME and not m.index else None
                    if val in tr:
                        if frame_bytes:
                            s |= frame_bytes
                        else:
                            self.ev('STORED_GLOBAL', pc, i)
                    elif frame_bytes and not cond:                 # an untainted store overwrites exactly its bytes
                        s -= frame_bytes
                    if val in fp and s:
                        self.ev('ADDRESS_ESCAPE', pc, i)
            elif (mem or mn.startswith(('vpush', 'vstm'))) and not mn.startswith(
                    ('ldr', 'ldm', 'pop', 'vldr', 'vldm', 'vpop', 'pld', 'pli', 'ldc', 'ldrex', 'push', 'stm')):
                # Any other store form (strex, VFP/NEON stores, stc, swp): tainted data reaching memory is unresolved.
                addr_regs = {mem[0].mem.base, mem[0].mem.index} if mem else set()
                if (reads - addr_regs) & tr:
                    self.ev('STORED_GLOBAL', pc, i)
                if s and (reads - addr_regs) & set(fp):
                    self.ev('ADDRESS_ESCAPE', pc, i)
            if mn.startswith(('push', 'stm')):
                vals = [o.reg for o in ops if o.type == R.ARM_OP_REG][(0 if mn.startswith('push') else 1):]
                if any(v in tr for v in vals):
                    self.ev('STORED_GLOBAL' if not mn.startswith('push') else 'STORED_STACK_PUSH', pc, i)
                if s and any(v in fp for v in vals):
                    self.ev('ADDRESS_ESCAPE', pc, i)
            if mn.startswith(('cmp', 'cmn', 'tst', 'teq')) and reads & tr:
                self.ev('COMPARED', pc, i)
            sets_flags = mn.startswith(('cmp', 'cmn', 'tst', 'teq')) or bool(getattr(i, 'update_flags', False))
            is_call = mn.startswith(('bl', 'blx')) and not mn.startswith(('bls', 'blt', 'ble', 'blo'))
            if is_call:
                targs = [r for r in ARG if r in tr]
                if s and any(r in fp for r in ARG):
                    self.ev('ADDRESS_ESCAPE', pc, i)
                ret = False
                if targs:
                    if ops and ops[0].type == R.ARM_OP_IMM:
                        callee = ops[0].imm
                        if depth >= MAX_DEPTH:
                            self.ev('DEPTH_LIMIT', pc, i)
                        elif self.img.ins(callee) is None:
                            self.ev('UNRESOLVED_CONTROL', pc, i)
                        else:
                            self.callees.add(callee)
                            self.ev('PASSED_TO_CALLEE', pc, i)
                            ret = self.explore(callee, set(targs), depth + 1)
                    else:
                        self.ev('PASSED_INDIRECT', pc, i)
                nt = set(t) - CALLER_SAVED
                if ret:
                    nt.add(R.ARM_REG_R0)
                nfp = {k: v for k, v in fp.items() if k not in CALLER_SAVED}
                work.append(nxt(pc + 4, nt, s, nfp, {}))           # the callee may change flags
                continue
            is_ret = (mn.startswith('bx') and ops and ops[0].type == R.ARM_OP_REG and ops[0].reg == R.ARM_REG_LR) or \
                     (mn.startswith(('pop', 'ldm')) and 'pc' in i.op_str)
            if is_ret:
                if R.ARM_REG_R0 in tr:
                    if depth == 0:
                        self.ev('RETURNED_TO_CALLER', pc, i)
                    else:
                        returned = True
                if R.ARM_REG_R0 in fp and s:
                    self.ev('ADDRESS_ESCAPE', pc, i)
                if cond:
                    work.append(nxt(pc + 4, t, s, fp, ck))
                continue
            if mn.startswith('b') and not mn.startswith(('bic', 'bfc', 'bfi', 'bkpt')) and ops and ops[0].type == R.ARM_OP_IMM:
                work.append(nxt(ops[0].imm, t, s, fp, ck))
                if cond:
                    work.append(nxt(pc + 4, t, s, fp, ck))
                continue
            if mn.startswith('bx') or R.ARM_REG_PC in writes:
                if tr or s:
                    self.ev('UNRESOLVED_CONTROL', pc, i)
                continue

            def write(reg, tainted):
                if tainted:
                    t.add(reg)
                    ck.pop(reg, None)
                elif not cond:
                    t.discard(reg)
                    fp.pop(reg, None)
                    ck.pop(reg, None)
                else:
                    c = ck.setdefault(reg, set())
                    c.add(i.cc)
                    if COMPLEMENT.get(i.cc) in c:                   # killed on both outcomes of the same flags
                        t.discard(reg)
                        fp.pop(reg, None)
                        ck.pop(reg, None)

            def slot_load(base, index):
                """May a load from [base(, index)] read a tainted frame slot?"""
                if base in FRAME:
                    return any(x[0] == base for x in s) if index else None
                return base in fp and bool(s)

            # Writeback bases: their new value derives from the base (and index) only, never from the data.
            block = mn.startswith(('push', 'pop', 'ldm', 'stm'))
            wb_base = None
            if block:
                wb_base = R.ARM_REG_SP if mn.startswith(('push', 'pop')) else ops[0].reg
            elif mem and getattr(i, 'writeback', False):
                wb_base = mem[0].mem.base
            if wb_base is not None and wb_base not in writes:
                wb_base = None
            if wb_base is not None:
                after_mem = [o for k, o in enumerate(ops) if mem and k > ops.index(mem[0])]
                idx = {mem[0].mem.index} if mem and mem[0].mem.index else set()
                idx |= {o.reg for o in after_mem if o.type == R.ARM_OP_REG}    # post-indexed register offset
                wb_taint = wb_base in tr or bool(idx & tr)
                wb_from_frame = wb_base in FRAME or wb_base in fp

            frame_lost = False
            if R.ARM_REG_SP in writes and any(x[0] == R.ARM_REG_SP for x in s):
                delta = None                                     # new sp - old sp, when statically known
                nregs = len([o for o in ops if o.type == R.ARM_OP_REG]) - (0 if mn.startswith(('push', 'pop')) else 1)
                if mn.startswith('push') or (mn.startswith('stmdb') and wb_base == R.ARM_REG_SP):
                    delta = -4 * nregs
                elif mn.startswith('pop') or (mn.startswith(('ldm', 'ldmia')) and wb_base == R.ARM_REG_SP and not mn.startswith('ldmd')):
                    delta = 4 * nregs
                elif wb_base == R.ARM_REG_SP and mem and not block:      # str rX,[sp,#-4]! / ldr rX,[sp],#4
                    post = [o for o in after_mem if o.type == R.ARM_OP_IMM]
                    if post:
                        delta = -post[0].imm if getattr(post[0], 'subtracted', False) else post[0].imm
                    elif not idx:
                        delta = mem[0].mem.disp
                elif mn in ('add', 'sub') and len(ops) == 3 and ops[0].reg == R.ARM_REG_SP and ops[1].type == R.ARM_OP_REG \
                        and ops[1].reg == R.ARM_REG_SP and ops[2].type == R.ARM_OP_IMM:
                    delta = ops[2].imm if mn == 'add' else -ops[2].imm
                if delta is None or cond:
                    frame_lost = True
                else:
                    s = {((b, d - delta) if b == R.ARM_REG_SP else (b, d)) for b, d in s}
            if R.ARM_REG_R11 in writes and any(x[0] == R.ARM_REG_R11 for x in s):
                frame_lost = True                                 # fp re-based while fp slots hold taint
            if frame_lost:
                self.ev('FRAME_LOST', pc, i)

            if mn.startswith('ldr') and mem and ops[0].type == R.ARM_OP_REG:
                m = mem[0].mem
                hit = slot_load(m.base, m.index)
                if hit is None:                                   # any tainted word overlapping the loaded bytes
                    hit = any((m.base, m.disp + b) in s for b in range(access_size(mn)))
                dests = [ops[0].reg] + ([ops[1].reg] if mn.startswith('ldrd') and ops[1].type == R.ARM_OP_REG else [])
                for d_ in dests:
                    if d_ != wb_base and d_ != R.ARM_REG_PC:
                        write(d_, hit)
            elif writes:
                if block and mn.startswith(('ldm', 'pop')):
                    tainted_in = wb_taint or bool(slot_load(ops[0].reg if not mn.startswith('pop') else R.ARM_REG_SP, 1))
                else:
                    tainted_in = bool(reads & tr)
                if tainted_in and mn.startswith(('and', 'bic', 'ubfx', 'uxt')):
                    self.ev('MASKED', pc, i)
                # Any non-load value computed from sp/fp or from a tracked frame address (arithmetic, copy, store
                # writeback) may address a stack slot: track it as a frame pointer, conservatively at any offset.
                from_frame = bool(reads & (set(FRAME) | set(fp))) and not mn.startswith(('ldr', 'ldm', 'pop'))
                for w_ in writes:
                    if w_ != R.ARM_REG_PC and w_ != wb_base:
                        write(w_, tainted_in)
                        if from_frame and w_ not in FRAME:
                            fp[w_] = ('frame', 0)
            if wb_base is not None:
                write(wb_base, wb_taint)
                if wb_from_frame and wb_base not in FRAME:
                    fp[wb_base] = ('frame', 0)
            if sets_flags:
                ck = {}
            work.append(nxt(pc + 4, t, s, fp, ck))
        return returned


def classify(events):
    if events.get('DEREFERENCED'):
        return 'CANDIDATE_POINTER_DEREFERENCED'
    if any(events.get(k) for k in UNRESOLVED_EVENTS):
        return 'UNRESOLVED'
    return 'PROVEN_NON_POINTER_INTERPROCEDURAL'


def analyse_site(img, addr, reg):
    x = Explorer(img)
    x.explore(addr + 4, {reg}, 0)
    return classify(x.events), dict(x.events), x.first, x.steps, sorted(hex(c) for c in x.callees)


def run(out_dir='reports/m26-prov'):
    img = P.Image(load_units(executable_only=True))
    m25 = [json.loads(l) for l in open('reports/m25-prov/pointer_scope_sites.jsonl')]
    sites = P.scan_constructions(img)
    assert len(sites) == len(m25) == 160, (len(sites), len(m25))
    recs = []
    for (a, reg, val, how, unit), old in zip(sites, m25):
        assert hex(a) == old['addr']
        cls, ev, first, steps, callees = analyse_site(img, a, reg)
        recs.append(dict(addr=hex(a), unit=unit, value=hex(val), how=how, m25_class=old['classification'],
                         m26_class=cls, events=ev, first_event=first, explored_states=steps, callees=callees))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'pointer_scope_ip_sites.jsonl', 'w') as f:
        for r in recs:
            f.write(json.dumps(r) + '\n')
    trans = Counter('%s->%s' % (r['m25_class'], r['m26_class']) for r in recs)
    reasons = Counter()
    for r in recs:
        if r['m26_class'] == 'UNRESOLVED':
            for k in UNRESOLVED_EVENTS:
                if r['events'].get(k):
                    reasons[k] += 1
    summ = dict(schema='m26-pointer-scope-ip-1', sites=len(recs), max_depth=MAX_DEPTH, budget=BUDGET,
                by_class=dict(Counter(r['m26_class'] for r in recs)), transitions=dict(trans),
                unresolved_reasons=dict(reasons),
                scope='interprocedural through direct calls (depth <= %d) with frame-slot tracking; globals, '
                      'indirect calls, callers of the construction function and run-time state not analysed' % MAX_DEPTH)
    (out / 'pointer_scope_ip_summary.json').write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    run()
