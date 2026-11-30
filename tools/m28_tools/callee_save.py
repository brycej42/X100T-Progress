# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 Gate 1: structural callee-save audit for the calls crossed by the 301 AAPCS-only witnesses.

AAPCS says a callee returns with r4-r11 and sp as it found them. This tool checks that, per callee, by exploring every
path from the entry (direct branches followed; nested direct calls checked recursively; memoized) under these rules:

  stack     sp is tracked as an exact delta from entry. push/stmdb sp!/str rX,[sp,#-4]! and pop/ldm sp!/ldr rX,[sp],#4,
            add/sub sp,sp,#imm and sp := fp +/- #imm (fp tracked as an exact sp delta) are modeled; any other sp write fails.
  saving    pushes form a stack of (delta, registers). A callee-saved register (r4-r11) may be written only while an
            enclosing push holds it. A pop must exactly undo the top push (same registers, same delta) and restores it.
  returns   pop {..., pc} undoing the outermost push, or bx lr with delta 0 and nothing still pushed.
  saved area a store with base sp (or a tracked fp) whose bytes reach a pushed save slot fails.
  fails     indirect branches or calls (other than the return), svc, a callee that fails, recursion still in progress,
            unknown control (unmapped or undecodable word), more than BUDGET explored states.
Residual assumption, stated: no store through some OTHER register aliases the callee's save slots (that would need
the frame address to escape; not checked here). Results are structural evidence, not a proof of AAPCS in general.
Offline. No camera."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from capstone import arm as A

REGNUM = {getattr(A, 'ARM_REG_R%d' % k): k for k in range(13)}
REGNUM.update({A.ARM_REG_SP: 13, A.ARM_REG_LR: 14, A.ARM_REG_PC: 15})
CALLEE = set(range(4, 12))
SP, FP, LR, PC = 13, 11, 14, 15
BUDGET = 6000


def _regs(i, skip=0):
    return [REGNUM[o.reg] for o in i.operands[skip:] if o.type == A.ARM_OP_REG and o.reg in REGNUM]


def _imm(i, k):
    return i.operands[k].imm if len(i.operands) > k and i.operands[k].type == A.ARM_OP_IMM else None


def access_bytes(i):
    """Bytes a store touches from its address (block forms: all registers)."""
    mn = i.mnemonic
    if mn.startswith(('stm', 'vstm', 'vpush')):
        regs = [o for o in i.operands[1:] if o.type == A.ARM_OP_REG]
        return 4 * len(regs) * (2 if any(i.reg_name(o.reg).startswith('d') for o in regs) else 1)
    if mn.startswith('vstr'):
        return 8 if i.reg_name(i.operands[0].reg).startswith('d') else 4
    if mn.startswith('strd'):
        return 8
    if mn.startswith('strb'):
        return 1
    if mn.startswith('strh'):
        return 2
    return 4


class Auditor:
    def __init__(self, units):
        self.u = units
        self.memo = {}          # entry -> (ok, reason)

    def check(self, entry):
        if entry in self.memo:
            ok, why = self.memo[entry]
            return ok, why if why != 'in progress' else 'recursion'
        self.memo[entry] = (False, 'in progress')
        res = self._explore(entry)
        self.memo[entry] = res
        return res

    def _explore(self, entry):
        seen = set()
        work = [(entry, 0, (), None)]          # pc, sp delta, push stack ((delta, regs), ...), fp delta or None
        n = 0
        while work:
            pc, d, stack, fpd = work.pop()
            key = (pc, d, stack, fpd)
            if key in seen:
                continue
            seen.add(key)
            n += 1
            if n > BUDGET:
                return False, 'budget'
            i = self.u.ins(pc)
            if i is None:
                return False, 'unknown control %#x' % pc
            r = self._step(i, d, stack, fpd)
            if isinstance(r, str):
                return False, '%s at %#x: %s %s' % (r, pc, i.mnemonic, i.op_str)
            work.extend(r)
        return True, 'ok'

    def _switch(self, i):
        """Bounded switch: `cmp rX,#n` (no intervening write to rX or flags) then `ldrls pc,[pc,rX,lsl #2]` (table of
        n+1 words at pc+8) or `addls pc,pc,rX,lsl #2` (n+1 instructions at pc+8). Anything else -> None."""
        if i.cc != A.ARM_CC_LS:
            return None
        if i.mnemonic == 'ldrls':
            op = i.operands[1] if len(i.operands) == 2 and i.operands[1].type == A.ARM_OP_MEM else None
            m = op.mem if op else None
            if not m or m.base != A.ARM_REG_PC or not m.index or m.disp or                     not (op.shift.type == A.ARM_SFT_LSL and op.shift.value == 2):
                return None
            idx, kind = m.index, 'table'
        elif i.mnemonic == 'addls' and _regs(i)[:2] == [PC, PC] and len(i.operands) == 3 and \
                i.operands[2].type == A.ARM_OP_REG and i.operands[2].shift.type == A.ARM_SFT_LSL and i.operands[2].shift.value == 2:
            idx, kind = i.operands[2].reg, 'branches'
        else:
            return None
        for back in range(1, 5):
            p = self.u.ins(i.address - 4 * back)
            if p is None:
                return None
            if p.mnemonic == 'cmp' and p.operands[0].type == A.ARM_OP_REG and p.operands[0].reg == idx and _imm(p, 1) is not None:
                n = _imm(p, 1)
                if n > 4096:
                    return None
                if kind == 'table':
                    words = [self.u.word(i.address + 8 + 4 * k) for k in range(n + 1)]
                    return None if None in words else words
                return [i.address + 8 + 4 * k for k in range(n + 1)]
            try:
                _, wr = p.regs_access()
            except Exception:
                return None
            if idx in wr or getattr(p, 'update_flags', False) or p.mnemonic.startswith(('cmn', 'tst', 'teq', 'b')):
                return None
        return None

    def _step(self, i, d, stack, fpd):
        mn, pc = i.mnemonic, i.address
        cond = i.cc not in (A.ARM_CC_AL, A.ARM_CC_INVALID)
        try:
            _, wr = i.regs_access()
        except Exception:
            return 'undecodable access'
        writes = {REGNUM[w] for w in wr if w in REGNUM}
        held = set().union(*[set(rs) for _, rs in stack]) if stack else set()
        nxt = [(pc + 4, d, stack, fpd)] if True else []

        def fall(nd, nstack, nfpd):
            return [(pc + 4, nd, nstack, nfpd)] + ([(pc + 4, d, stack, fpd)] if cond else [])

        if mn.startswith('svc'):
            return 'svc'
        # ---- calls
        if mn.startswith(('bl', 'blx')) and not mn.startswith(('bls', 'blt', 'ble', 'blo')):
            if _imm(i, 0) is None:
                return 'indirect call'
            ok, why = self.check(_imm(i, 0) & 0xFFFFFFFF)
            if not ok:
                return 'callee %#x fails (%s)' % (_imm(i, 0), why)
            return [(pc + 4, d, stack, fpd)]
        # ---- push / pop forms
        mem = [o for o in i.operands if o.type == A.ARM_OP_MEM]
        push = pop = None
        if mn.startswith('push') or (mn.startswith('stmdb') and _regs(i)[:1] == [SP] and getattr(i, 'writeback', False)):
            push = sorted(_regs(i, 0 if mn.startswith('push') else 1))
        elif mn.startswith('pop') or (mn in ('ldm', 'ldmia') and _regs(i)[:1] == [SP] and getattr(i, 'writeback', False)):
            pop = sorted(_regs(i, 0 if mn.startswith('pop') else 1))
        elif mn == 'str' and mem and mem[0].mem.base == A.ARM_REG_SP and getattr(i, 'writeback', False) \
                and mem[0].mem.disp == -4 and len(i.operands) == 2:
            push = _regs(i)[:1]
        elif mn == 'ldr' and mem and mem[0].mem.base == A.ARM_REG_SP and getattr(i, 'writeback', False) \
                and len(i.operands) == 3 and _imm(i, 2) == 4:
            pop = _regs(i)[:1]
        if push is not None:
            if cond:
                return 'conditional push'
            return [(pc + 4, d - 4 * len(push), stack + ((d - 4 * len(push), tuple(push)),), fpd)]
        if pop is not None:
            norm = lambda rs: tuple(sorted(PC if r == LR else r for r in rs))       # pop {.., pc} undoes push {.., lr}
            if not stack or norm(pop) != norm(stack[-1][1]):
                return 'pop does not undo the top push'
            if d != stack[-1][0]:
                return 'pop at a different sp'
            nd, nstack = d + 4 * len(pop), stack[:-1]
            if PC in pop:
                if nstack or nd != 0:
                    return 'return with a frame still pushed'
                return [(pc + 4, d, stack, fpd)] if cond else []
            return fall(nd, nstack, fpd)
        # ---- return / branches
        if mn.startswith('bx'):
            if _regs(i) != [LR]:
                return 'indirect branch'
            if d != 0 or stack:
                return 'bx lr with frame'
            return [(pc + 4, d, stack, fpd)] if cond else []
        if mn == 'b' or (mn.startswith('b') and _imm(i, 0) is not None and not mn.startswith(('bic', 'bfc', 'bfi', 'bkpt'))):
            t = _imm(i, 0) & 0xFFFFFFFF
            return [(t, d, stack, fpd)] + ([(pc + 4, d, stack, fpd)] if cond else [])
        if PC in writes:
            targets = self._switch(i)
            if targets is None:
                return 'computed pc write'
            return [(t, d, stack, fpd) for t in targets] + [(pc + 4, d, stack, fpd)]   # cond fails: falls through
        # ---- stores into the save area
        if mn.startswith(('str', 'stm', 'vstr', 'vstm', 'vpush')) and mem:
            m = mem[0].mem
            base = d if m.base == A.ARM_REG_SP else (fpd if m.base == A.ARM_REG_R11 and fpd is not None else None)
            if base is not None and stack:
                lo = base + m.disp
                hi = lo + access_bytes(i)
                for pd, rs in stack:
                    if lo < pd + 4 * len(rs) and hi > pd:
                        return 'store into a save slot'
        # ---- sp and fp arithmetic
        nd, nfpd = d, fpd
        if SP in writes:
            ops = _regs(i)
            if mn in ('add', 'sub') and ops[:2] == [SP, SP] and _imm(i, 2) is not None:
                nd = d + (_imm(i, 2) if mn == 'add' else -_imm(i, 2))
            elif mn in ('add', 'sub') and ops[:2] == [SP, FP] and _imm(i, 2) is not None and fpd is not None:
                nd = fpd + (_imm(i, 2) if mn == 'add' else -_imm(i, 2))
            elif mn == 'mov' and ops == [SP, FP] and fpd is not None:
                nd = fpd
            elif mem and getattr(i, 'writeback', False) and mem[0].mem.base == A.ARM_REG_SP:
                return 'sp writeback form not modeled'
            else:
                return 'sp written'
            if cond:
                return 'conditional sp change'
        if FP in writes:
            ops = _regs(i)
            if mn in ('add', 'sub') and ops[:2] == [FP, SP] and _imm(i, 2) is not None and not cond:
                nfpd = d + (_imm(i, 2) if mn == 'add' else -_imm(i, 2))
            elif mn == 'mov' and ops == [FP, SP] and not cond:
                nfpd = d
            else:
                nfpd = None
        bad = (writes & CALLEE) - held
        if bad:
            return 'writes r%s without saving it' % min(bad)
        return fall(nd, stack, nfpd)
