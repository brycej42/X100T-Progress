# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 2: memory-effect oracle v2.

v1 (reports/m20_tools/arm_memory_oracle.py) is left untouched so M20-M25 stay reproducible. v2 wraps v1 and
corrects three defects found in M25/M26:

1. Coprocessor op1 (bits[25:20]) decides the class (ARMv7-A/R A32 coprocessor table):
     00000x UNDEFINED, 00010x MCRR/MRRC (VMOV two-core-register forms for cp10/11) -> NOT memory.
   v1 treated every bits[27:25]==110 word as LDC/STC.                                  (over-count; conservative)
2. Coprocessor load/store addressing (P, U, W, imm8):
     P=1 W=0  offset:   address Rn +/- imm8*4, ONE element (VLDR/VSTR: 4 bytes cp10, 8 bytes cp11)
     P=1 W=1  pre-index (VFP: VLDMDB/VPUSH): first address Rn - imm8*4, imm8 words
     P=0 W=1  post-index / increment-after (VLDMIA/VPOP): first address Rn, imm8 words
     P=0 W=0 U=1 unindexed (LDC/STC option form): address Rn
   v1 used imm8 as a register COUNT anchored at Rn for every form, so a VLDR's real footprint
   [Rn+imm8*4, +width) could lie outside the modeled one.                               (SOUNDNESS defect)
   Generic (non-VFP) LDC/STC transfer lengths are coprocessor-defined: v2 marks the footprint unknown, so the
   effect is UNKNOWN whatever the base.
3. Block transfers (LDM/STM) with Rn == PC: the base is the architectural PC, exactly instruction address + 8.
   v1 labelled it a general register (TOP). v2 keeps these sites in the population and evaluates them exactly.

Unchanged from v1: single-transfer PC-relative/PC-base loads and stores, and coprocessor transfers with Rn == PC
(literal-style reads of the image), stay outside the candidate-relevant population, as defined in M20.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
import interval_domain as D
from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import LITERAL
from m25_tools.coproc_fields import coproc_class

PC = 15


class Effect:
    """One child memory effect. `base_reg` None with `pc_exact` set means the base is exactly that value."""
    __slots__ = ('base_reg', 'pc_exact', 'index_reg', 'imm', 'shift', 'mode', 'child_off', 'width', 'form', 'kind',
                 'unknown_footprint')

    def __init__(self, base_reg, index_reg, imm, shift, mode, child_off, width, form, kind, pc_exact=None,
                 unknown_footprint=False):
        self.base_reg, self.index_reg, self.imm, self.shift, self.mode = base_reg, index_reg, imm, shift, mode
        self.child_off, self.width, self.form, self.kind = child_off, width, form, kind
        self.pc_exact, self.unknown_footprint = pc_exact, unknown_footprint


def decode(word, addr):
    """Return (status, effects, form). status: 'memory' (candidate-relevant effects follow), 'non_memory',
    or 'excluded_pc' (memory, but a PC-based single/coprocessor transfer outside the population)."""
    w = word & 0xFFFFFFFF
    op = (w >> 25) & 0x7
    if op == 0b110:
        return _coproc(w, addr)
    d = O.decode_a32(w, addr=addr)
    if not d.is_memory or not d.effects:
        return 'non_memory', [], d.form
    e = d.effects[0]
    if op == 0b100 and ((w >> 16) & 0xF) == PC:
        if (w & 0xFFFF) == 0:                                   # empty list: UNPREDICTABLE
            return 'memory', [Effect(None, None, 0, 0, 'block', 0, 4, d.form, e.kind, pc_exact=addr,
                                     unknown_footprint=True)], d.form + '_pcbase'
        return 'memory', block_pc_effects(w, addr), d.form + '_pcbase'
    if e.addr_mode == LITERAL or e.base_kind == 'base_pc':
        return 'excluded_pc', [], d.form
    return 'memory', _expand(e, d.form), d.form


def _expand(e, form, pc_exact=None):
    if e.addr_mode == 'block' and e.transfer_count > 1:
        return [Effect(None if pc_exact is not None else e.base_reg, e.index_reg, e.imm_offset, e.shift_amount,
                       e.addr_mode, k * e.width, e.width, form, e.kind, pc_exact)
                for k in range(e.transfer_count)]
    return [Effect(None if pc_exact is not None else e.base_reg, e.index_reg, e.imm_offset, e.shift_amount,
                   e.addr_mode, 0, e.width * e.transfer_count, form, e.kind, pc_exact)]


def _block_pc_first(w, n):
    """Byte offset of the lowest transferred word relative to the PC base, for an LDM/STM with n registers."""
    P, U = (w >> 24) & 1, (w >> 23) & 1
    if U:
        return 4 if P else 0
    return -4 * n + (0 if P else 4)


def _coproc(w, addr):
    cls, is_mem = coproc_class(w)
    if not is_mem:
        return 'non_memory', [], cls
    P, U, W, L = (w >> 24) & 1, (w >> 23) & 1, (w >> 21) & 1, (w >> 20) & 1
    Rn, imm8, cp = (w >> 16) & 0xF, w & 0xFF, (w >> 8) & 0xF
    if Rn == PC:
        return 'excluded_pc', [], cls
    kind = 'read' if L else 'write'
    vfp = cp in (10, 11) and ((w >> 28) & 0xF) != 0xF
    if vfp:
        if P == 1 and W == 0:                                   # VLDR / VSTR: one element at Rn +/- imm8*4
            width = 8 if cp == 11 else 4
            off = (imm8 * 4) if U else -(imm8 * 4)
            return 'memory', [Effect(Rn, None, off, 0, 'offset', 0, width, cls, kind)], cls
        if imm8 == 0 or (P == 1 and U == 1):                   # UNPREDICTABLE / UNDEFINED combinations
            return 'memory', [Effect(Rn, None, 0, 0, 'block', 0, 4, cls, kind, unknown_footprint=True)], cls
        first = -(imm8 * 4) if P == 1 else 0                    # DB (P=1,U=0,W=1) or IA (P=0,U=1)
        return 'memory', [Effect(Rn, None, first, 0, 'block', 4 * k, 4, cls, kind) for k in range(imm8)], cls
    # generic LDC/STC (incl. LDC2/STC2): transfer length coprocessor-defined -> footprint unknown
    off = ((imm8 * 4) if U else -(imm8 * 4)) if P == 1 else 0
    return 'memory', [Effect(Rn, None, off, 0, 'offset', 0, 4, cls, kind, unknown_footprint=True)], cls


def evaluate(eff, regs, reg_key):
    """Classify one effect. `reg_key` maps an ARM register number to the key used in `regs`."""
    if eff.unknown_footprint:
        return 'UNKNOWN', D.TOP
    if eff.pc_exact is not None:
        base = D.exact(eff.pc_exact)
    else:
        k = reg_key.get(eff.base_reg)
        base = regs.get(k, D.TOP) if k is not None else D.TOP
    val = base
    if eff.mode != 'post_index':
        if eff.imm:
            val = D.add(val, D.exact(eff.imm))
        if eff.index_reg is not None:
            idx = regs.get(reg_key.get(eff.index_reg), D.TOP)
            val = D.add(val, D.lsl(idx, eff.shift) if eff.shift else idx)
    if eff.child_off:
        val = D.add(val, D.exact(eff.child_off))
    return D.overlap(val, eff.width), val


def block_pc_effects(word, addr):
    """v2 effects for an LDM/STM with Rn == PC, laid out from the lowest transferred word (exact)."""
    w = word & 0xFFFFFFFF
    n = bin(w & 0xFFFF).count('1')
    lo = (addr + 8 + _block_pc_first(w, n)) & 0xFFFFFFFF
    kind = 'read' if (w >> 20) & 1 else 'write'
    return [Effect(None, None, 0, 0, 'block', 4 * k, 4, 'LDM' if kind == 'read' else 'STM', kind, pc_exact=lo)
            for k in range(n)]
