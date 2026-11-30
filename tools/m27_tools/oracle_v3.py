# SPDX-License-Identifier: GPL-2.0-or-later
"""M27: memory-effect oracle v3 = oracle v2 + the block-transfer direction fix.

Defect found in M27 by the independent witness checker (two footprints, two decoders): for LDM/STM with a general
register base, v1 (reports/m20_tools/arm_memory_oracle.py) and therefore v2 lay out every block as increment-after
from Rn, ignoring P (before/after) and U (up/down). The architectural layout of n registers is
    IA (P=0,U=1): Rn .. Rn+4n-4        IB (P=1,U=1): Rn+4 .. Rn+4n
    DA (P=0,U=0): Rn-4n+4 .. Rn        DB (P=1,U=0): Rn-4n .. Rn-4     (PUSH = STMDB sp!)
so a DB/DA/IB footprint could lie outside the modeled one.                                  (SOUNDNESS defect)
M26 fixed the direction only for Rn == PC (oracle_v2.block_pc_effects). v1 and v2 stay unchanged so M20-M26 remain
reproducible. Everything else is v2."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from m26_tools import oracle_v2 as V

PC = 15
Effect = V.Effect
evaluate = V.evaluate
block_pc_effects = V.block_pc_effects


def block_first(word, n):
    """Byte offset of the lowest transferred word relative to Rn for an LDM/STM of n registers."""
    P, U = (word >> 24) & 1, (word >> 23) & 1
    if U:
        return 4 if P else 0
    return -4 * n + (0 if P else 4)


def decode(word, addr):
    status, effs, form = V.decode(word, addr)
    w = word & 0xFFFFFFFF
    if status == 'memory' and ((w >> 25) & 7) == 0b100 and ((w >> 16) & 0xF) != PC and (w >> 28) != 0xF:
        n = bin(w & 0xFFFF).count('1')
        if n and len(effs) == n and all(e.mode == 'block' and e.width == 4 for e in effs):
            first = block_first(w, n)
            effs = [Effect(e.base_reg, e.index_reg, first, e.shift, e.mode, 4 * k, 4, e.form, e.kind,
                           pc_exact=e.pc_exact, unknown_footprint=e.unknown_footprint) for k, e in enumerate(effs)]
        elif n:
            effs = [Effect(e.base_reg, e.index_reg, 0, e.shift, e.mode, 0, 4, e.form, e.kind, unknown_footprint=True)
                    for e in effs]
    return status, effs, form
