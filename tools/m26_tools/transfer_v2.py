# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 2: sound register-transfer wrapper (transfer v2).

The M18/M19 `Analyzer.transfer` (reports/m19_tools/m19_effective_address.py) is left unchanged so M18-M25 stay
reproducible. Review in M26 found four defects in it:
  1. base WRITEBACK ([rN,#imm]! and post-index [rN],#imm / [rN],rM) is never applied - rN keeps its old value;
  2. loads other than a plain `ldr` (ldrb, ldrh, ldrd, ...) return without setting their destination to TOP,
     and multi-destination instructions (ldm/pop, ldrd, umull, ...) only clear the first destination;
  3. CONDITIONAL writes are applied as if unconditional (`movwne r1,#k` makes r1 exactly k on both paths);
  4. at calls only r0-r3/r12 are clobbered, i.e. AAPCS callee-saved preservation of r4-r11 (and sp) IS assumed
     (earlier reports said it was not).
transfer_v2 fixes 1-3 and keeps 4 as an explicitly stated assumption:
  * every register the instruction writes (Capstone regs_access, status registers excluded) that the precise
    M19 rules do not assign becomes TOP;
  * loads: all destinations TOP, except the M18 immutable-firmware `ldr` case (exact base in a read-only region);
  * writeback: the base becomes base + offset (pre/post index, from the independent v1 oracle decode) or
    base +/- 4n for block transfers; TOP when the step is unknown;
  * a conditional instruction joins each written register's new value with its old value.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE.parent / 'm17_tools', HERE.parent):
    sys.path.insert(0, str(p))
from capstone import arm
import interval_domain as D
from m20_tools import arm_memory_oracle as O

STATUS = {getattr(arm, n) for n in ('ARM_REG_CPSR', 'ARM_REG_APSR', 'ARM_REG_APSR_NZCV', 'ARM_REG_SPSR',
                                    'ARM_REG_FPSCR', 'ARM_REG_FPSCR_NZCV') if hasattr(arm, n)}
REGNUM = {i: getattr(arm, 'ARM_REG_R%d' % i) for i in range(13)}
REGNUM[13], REGNUM[14], REGNUM[15] = arm.ARM_REG_SP, arm.ARM_REG_LR, arm.ARM_REG_PC
ASSUMPTION = 'AAPCS: a called function preserves r4-r11 and sp; calls clobber r0-r3, r12 and lr.'


class _Recording(dict):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.assigned = set()

    def __setitem__(self, key, value):
        self.assigned.add(key)
        super().__setitem__(key, value)


def _conditional(ins):
    return getattr(ins, 'cc', arm.ARM_CC_AL) not in (arm.ARM_CC_AL, arm.ARM_CC_INVALID)


def transfer_v2(az, ins, regs):
    """Apply `ins` to the abstract register state `regs` (dict keyed by Capstone register ids), soundly."""
    try:
        _, wr = ins.regs_access()
        writes = set(wr) - STATUS - {arm.ARM_REG_PC}
    except Exception:
        writes = set()
    old = {r: regs.get(r, D.TOP) for r in writes}
    rec = _Recording(regs)
    word = int.from_bytes(ins.bytes, 'little')
    d = O.decode_a32(word, addr=ins.address)
    mn = ins.mnemonic
    is_mem = d.is_memory and d.effects and (word >> 25) & 0x7 != 0b110 and not mn.startswith(('push', 'pop')) \
        or mn.startswith(('ldm', 'stm', 'push', 'pop'))
    if is_mem:
        e = d.effects[0] if d.effects else None
        base_key = REGNUM.get(e.base_reg) if e is not None else None
        base_val = regs.get(base_key, D.TOP) if base_key is not None else D.TOP
        # 1. destinations of loads become TOP (immutable-firmware ldr handled by the M19 rule below)
        az.transfer(ins, rec)          # keeps the M18 immutable-word resolution for plain `ldr`
        for r in writes:
            if r not in rec.assigned:
                rec[r] = D.TOP
        # 2. writeback
        if e is not None and base_key is not None and e.writeback and base_key in writes:
            if e.addr_mode == 'block':
                n = e.transfer_count
                step = 4 * n if (word >> 23) & 1 else -4 * n
                new_base = D.add(base_val, D.exact(step & 0xFFFFFFFF))
            elif e.index_reg is not None:
                new_base = D.TOP
            elif e.imm_offset is not None:
                new_base = D.add(base_val, D.exact(e.imm_offset & 0xFFFFFFFF))
            else:
                new_base = D.TOP
            loaded_into_base = d.effects[0].kind in ('read', 'read_modify_write') and \
                ins.operands and ins.operands[0].type == arm.ARM_OP_REG and ins.operands[0].reg == base_key \
                and e.addr_mode != 'block'
            rec[base_key] = D.TOP if loaded_into_base else new_base
    else:
        az.transfer(ins, rec)
        for r in writes:
            if r not in rec.assigned:
                rec[r] = D.TOP
    # 3. conditional instructions: each written register may keep its old value
    if _conditional(ins):
        for r in set(rec.assigned) | writes:
            new = rec.get(r, D.TOP)
            prev = old.get(r, regs.get(r, D.TOP))
            rec[r] = D.join(prev, new)
    regs.clear()
    regs.update(rec)


def summarize_v2(az, fn):
    """M18 one-pass r0-at-return summary, computed with transfer_v2."""
    from m19_effective_address import ARGS
    regs = {r: D.TOP for r in ARGS}
    ret = None
    for ins in fn:
        if not hasattr(ins, 'operands'):
            regs.clear()
            continue
        if ins.mnemonic in ('pop', 'ldm') and 'pc' in ins.op_str or ins.mnemonic == 'bx':
            r0 = regs.get(arm.ARM_REG_R0, D.TOP)
            ret = r0 if ret is None else D.join(ret, r0)
        transfer_v2(az, ins, regs)
    return ret if ret is not None and ret[0] == 'exact' else D.TOP
