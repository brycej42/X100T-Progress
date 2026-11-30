# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 17 host-only adversarial controls (HOST SYNTHETIC). Exercise the sound interval domain and the CFG
abstract interpreter against hostile fixtures, cross-checked by an independent reference decoder. No camera."""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports/m17_tools'))
sys.path.insert(0, str(DEV / 'src'))

import interval_domain as D
import m17_fixture_oracle as O
import capstone
from capstone import arm

MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
MD.detail = True

# ---- interval-domain soundness ----

def test_boundary_overlap_full_width():
    ov = lambda a, w: D.overlap(D.exact(a), w)
    assert ov(0x4cffff, 1) == 'NO_OVERLAP'
    assert ov(0x4d0000, 1) == 'OVERLAP'
    assert ov(0x4d0001, 1) == 'OVERLAP'
    assert ov(0x63ffff, 1) == 'OVERLAP'
    assert ov(0x640000, 1) == 'NO_OVERLAP'       # end exclusive
    assert ov(0x640001, 1) == 'NO_OVERLAP'
    assert ov(0x4cfffe, 4) == 'OVERLAP'           # 4-byte access crosses start -> definitely touches
    assert ov(0x63ffff, 4) == 'OVERLAP'           # 4-byte access crosses end -> byte 0x63ffff is inside


def test_32bit_wrap_arithmetic():
    assert D.add(D.exact(0xfffffff0), D.exact(0x40)) == D.exact(0x30)   # wraps to low memory
    assert D.sub(D.exact(0x10), D.exact(0x20)) == D.exact(0xfffffff0)   # borrow
    # low arithmetic near candidate
    v = D.add(D.exact(0x4c0000), D.exact(0x10000))
    assert D.overlap(v, 1) == 'OVERLAP'


def test_and_mask_bounds_unknown():
    assert D.and_(D.TOP, D.exact(0xff)) == ('ival', 0, 0xff)             # bounded
    assert D.overlap(D.and_(D.TOP, D.exact(0xff)), 1) == 'NO_OVERLAP'    # 0..255 never reaches candidate


def test_unknown_is_never_safe():
    assert D.overlap(D.TOP, 4) == 'UNKNOWN'                              # never NO_OVERLAP
    # an unknown base plus a small offset stays unknown
    assert D.overlap(D.add(D.TOP, D.exact(8)), 4) == 'UNKNOWN'


def test_bottom_is_impossible_not_unknown():
    assert D.overlap(D.BOTTOM, 4) == 'IMPOSSIBLE'
    assert D.BOTTOM != D.TOP


def test_join_is_conservative():
    # one branch safe (below), one branch into candidate -> join must be MAY_OVERLAP, not safe
    safe = D.exact(0x100000)
    hit = D.exact(0x500000)
    j = D.join(safe, hit)
    assert D.overlap(j, 1) == 'MAY_OVERLAP'


def test_widen_terminates_to_top():
    old = D.ival(0x4d0000, 0x4d0010)
    new = D.ival(0x4d0000, 0x4d0100)   # grew
    assert D.widen(old, new) == D.TOP


# ---- independent decoder oracle vs capstone on the fixture subset ----

def _cap(word):
    ins = next(MD.disasm(struct.pack('<I', word), 0x1000), None)
    return ins.mnemonic if ins else None


def test_oracle_agrees_with_capstone_on_fixtures():
    def movw(rd, imm): return 0xe3000000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def movt(rd, imm): return 0xe3400000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def str_imm(rt, rn, off): return 0xe5800000 | (rn << 16) | (rt << 12) | (off & 0xfff)
    def ldr_ri(rt, rn, rm): return 0xe7900000 | (rn << 16) | (rt << 12) | rm
    for w, want in [(movw(0, 0x1234), 'movw'), (movt(0, 0x4d), 'movt'), (str_imm(1, 0, 4), 'str'), (ldr_ri(1, 0, 2), 'ldr')]:
        o = O.decode(w)['mnemonic']
        c = _cap(w)
        assert o == want, (hex(w), o, want)
        assert c is not None and c.startswith(want), (hex(w), c, want)


# ---- adversarial program fixtures interpreted end-to-end ----

def _interp(words):
    """Run the production transfer functions over a straight-line fixture; return the final classification of the
    last memory op."""
    import m17_effective_address as A
    data = b''.join(struct.pack('<I', w) for w in words)
    regs = {}
    last = None
    for off in range(0, len(data), 4):
        ins = next(MD.disasm(data[off:off + 4], 0x200000 + off), None)
        if ins is None:
            continue
        ev = A.eff_value(ins, regs)
        if ev is not None:
            last = D.overlap(*ev)
        A.transfer(ins, regs, lambda a: None)
    return last


def test_fixture_candidate_hidden_in_arithmetic():
    def movw(rd, imm): return 0xe3000000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def movt(rd, imm): return 0xe3400000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def add_imm(rd, rn, imm): return 0xe2800000 | (rn << 16) | (rd << 12) | (imm & 0xff)
    def str_imm(rt, rn, off): return 0xe5800000 | (rn << 16) | (rt << 12) | (off & 0xfff)
    # r0 = 0x4c0000 ; r0 += 0x10 (x?) then store -> below candidate still; make it reach: 0x4cff00 + 0x200 via disp
    prog = [movw(0, 0xff00), movt(0, 0x4c), str_imm(1, 0, 0x200)]   # 0x4cff00 + 0x200 = 0x4d0100
    assert _interp(prog) == 'OVERLAP'


def test_fixture_scalar_constant_false_positive():
    # a constant inside candidate used only as a cmp scalar, never a base -> no memory classification
    def movw(rd, imm): return 0xe3000000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def movt(rd, imm): return 0xe3400000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def cmp_imm(rn, imm): return 0xe3500000 | (rn << 16) | (imm & 0xff)
    prog = [movw(0, 0), movt(0, 0x4d), cmp_imm(0, 5)]
    assert _interp(prog) is None     # no memory op -> not classified as a pointer


def test_fixture_unknown_base_stays_unknown():
    def ldr_imm(rt, rn, off): return 0xe5900000 | (rn << 16) | (rt << 12) | (off & 0xfff)
    def str_imm(rt, rn, off): return 0xe5800000 | (rn << 16) | (rt << 12) | (off & 0xfff)
    prog = [ldr_imm(4, 5, 0), str_imm(1, 4, 0)]    # base r4 loaded from unknown r5 -> UNKNOWN
    assert _interp(prog) == 'UNKNOWN'
