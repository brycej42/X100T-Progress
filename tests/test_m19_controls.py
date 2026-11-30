# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 19 host-only controls (HOST SYNTHETIC): post-indexed-access coverage (the M17/M18 soundness gap),
immutable-vs-mutable discipline, weak-update/unknown-writer conservatism, and the metamorphic monotonicity properties.
No camera."""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports/m17_tools'))
sys.path.insert(0, str(DEV / 'reports/m18_tools'))
sys.path.insert(0, str(DEV / 'reports/m19_tools'))
sys.path.insert(0, str(DEV / 'src'))

import interval_domain as D
import capstone
from capstone import arm

MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM); MD.detail = True


def movw(rd, imm): return 0xe3000000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
def movt(rd, imm): return 0xe3400000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
def str_imm(rt, rn, off): return 0xe5800000 | (rn << 16) | (rt << 12) | (off & 0xfff)
def ldr_post(rt, rn, off): return 0xe4900000 | (rn << 16) | (rt << 12) | (off & 0xfff)   # ldr rt,[rn],#off (post-index)
def ldr_imm(rt, rn, off): return 0xe5900000 | (rn << 16) | (rt << 12) | (off & 0xfff)


def _interp(words):
    import m19_effective_address as A
    class FakeImg:
        regions = []
        def read(self, a, n):
            raise ValueError('no image')
    az = A.Analyzer(FakeImg())
    data = b''.join(struct.pack('<I', w) for w in words)
    regs = {}
    last = None
    for off in range(0, len(data), 4):
        ins = next(MD.disasm(data[off:off + 4], 0x200000 + off), None)
        if ins is None:
            continue
        ev = az.eff(ins, regs)
        if ev is not None:
            last = D.overlap(*ev)
        az.transfer(ins, regs)
    return last


def test_post_indexed_access_is_now_analyzed():
    """The M17/M18 soundness gap: a post-indexed store into the candidate must be classified, not skipped."""
    # r0 = 0x4d0100 (inside candidate); str r1,[r0],#4 (post-index) -> must be OVERLAP, not None/skipped
    prog = [movw(0, 0x0100), movt(0, 0x4d), ldr_post(1, 0, 4)]  # ldr r1,[r0],#4 with r0 in candidate
    assert _interp(prog) == 'OVERLAP'


def test_post_indexed_unknown_base_is_unknown_not_skipped():
    # post-indexed access with unknown base -> UNKNOWN (classified), not None (skipped)
    assert _interp([ldr_post(1, 5, 4)]) == 'UNKNOWN'


def test_offset_access_still_works():
    assert _interp([movw(0, 0), movt(0, 0x4d), str_imm(1, 0, 0)]) == 'OVERLAP'
    assert _interp([movw(0, 0), movt(0, 0x10), str_imm(1, 0, 0)]) == 'NO_OVERLAP'


def test_mutable_load_is_top_not_safe():
    # a pointer loaded from an unknown (mutable) base is TOP -> UNKNOWN, never NO_OVERLAP
    assert _interp([ldr_imm(4, 5, 0), str_imm(1, 4, 0)]) == 'UNKNOWN'


def test_metamorphic_no_writer_is_not_immutable():
    # Conceptual control (E2): an object with no observed writer must NOT be treated as safe-constant.
    # Modeled: an unknown-base load (writer unknown) stays UNKNOWN, never NO_OVERLAP.
    assert _interp([ldr_imm(0, 7, 0), str_imm(1, 0, 0)]) == 'UNKNOWN'


def test_boundary_full_width_preserved():
    ov = lambda a, w: D.overlap(D.exact(a), w)
    assert ov(0x640000, 1) == 'NO_OVERLAP'
    assert ov(0x4cfffe, 4) == 'OVERLAP'
    assert ov(0x63ffff, 4) == 'OVERLAP'
