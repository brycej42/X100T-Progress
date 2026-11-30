# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 2: architectural field reconstruction for the A32 coprocessor / block-transfer encodings behind
the ORACLE_ONLY disagreements. Independent of Capstone and of the production oracle's class selection.

ARMv7-A/R A32 coprocessor space (cond != 1111, bits[27:25] == 0b110), keyed by op1 = bits[25:20]:
  op1 == 0b00000x            -> UNDEFINED
  op1 == 0b00010x            -> MCRR (L=0) / MRRC (L=1): two core registers <-> coprocessor, NO memory access
                                (coproc 10/11: VMOV between two core registers and a doubleword / two singles)
  op1 == 0b0xxxx0, otherwise -> STC / VSTR / VSTM / VPUSH (memory write)
  op1 == 0b0xxxx1, otherwise -> LDC / VLDR / VLDM / VPOP (memory read)
cond == 1111 in this space selects the unconditional forms (LDC2/STC2/MCRR2/MRRC2) with the same op1 split.
Block transfers (bits[27:25] == 0b100): Rn == 15 is a PC-based block access (UNPREDICTABLE with writeback).
"""


def coproc_class(word):
    """Classify a word whose bits[27:25] == 0b110. Returns (class, is_memory)."""
    w = word & 0xFFFFFFFF
    assert (w >> 25) & 0x7 == 0b110
    op1 = (w >> 20) & 0x3F                  # bits[25:20]
    unconditional = ((w >> 28) & 0xF) == 0xF
    coproc = (w >> 8) & 0xF
    suffix = '2' if unconditional else ''
    if (op1 & 0b111110) == 0b000000:
        return 'UNDEFINED', False
    if (op1 & 0b111110) == 0b000100:
        if coproc in (10, 11) and not unconditional:
            return 'VMOV_two_core_registers', False
        return ('MRRC' if op1 & 1 else 'MCRR') + suffix, False
    if coproc in (10, 11) and not unconditional:
        return ('VLDR_or_VLDM' if op1 & 1 else 'VSTR_or_VSTM'), True
    return ('LDC' if op1 & 1 else 'STC') + suffix, True


def block_pc_footprint(word, addr):
    """For an LDM/STM with Rn == PC, the base is the EXACT value addr+8. Return (lo, hi_exclusive) of the
    transferred words, or None if Rn != PC or the register list is empty."""
    w = word & 0xFFFFFFFF
    if (w >> 25) & 0x7 != 0b100 or ((w >> 16) & 0xF) != 15:
        return None
    n = bin(w & 0xFFFF).count('1')
    if n == 0:
        return None
    P, U = (w >> 24) & 1, (w >> 23) & 1
    base = (addr + 8) & 0xFFFFFFFF
    if U:   # increment after / before
        lo = base + (4 if P else 0)
    else:   # decrement after / before
        lo = base - 4 * n + (0 if P else 4)
    return lo & 0xFFFFFFFF, (lo + 4 * n) & 0xFFFFFFFF
