# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 18 host-only controls (HOST SYNTHETIC): interprocedural/points-to soundness, witness checking, and
mutation/metamorphic properties. No camera."""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports/m17_tools'))
sys.path.insert(0, str(DEV / 'reports/m18_tools'))
sys.path.insert(0, str(DEV / 'src'))

import interval_domain as D
import witness_checker as WC


# ---- witness checker: accepts valid, rejects corrupt (Gates 18-20) ----

def _witness(**kw):
    base = dict(access_id='abc', pc='0x900000', fn='0x900000', mnem='ldr', width=4,
                value="('exact', 1048576)", outcome='NO_OVERLAP', candidate=['0x4d0000', '0x640000'])
    base.update(kw)
    return base


def test_checker_accepts_valid_no_overlap():
    ok, _ = WC.check(_witness(value="('exact', 1048576)"))   # 0x100000, below candidate
    assert ok is True


def test_checker_rejects_wrong_overlap_claim():
    ok, reason = WC.check(_witness(value="('exact', 5242880)"))  # 0x500000, inside candidate -> not NO_OVERLAP
    assert ok is False and 'recompute' in reason


def test_checker_rejects_top_value():
    ok, reason = WC.check(_witness(value="('top',)"))
    assert ok is False


def test_checker_rejects_width_mismatch():
    ok, reason = WC.check(_witness(mnem='ldrb', width=4))
    assert ok is False and 'width' in reason


def test_checker_rejects_malformed():
    assert WC.check({'pc': '0x1'})[0] is False
    assert WC.check(_witness(candidate=['0x0', '0x1']))[0] is False


def test_checker_rejects_interval_that_reaches():
    ok, _ = WC.check(_witness(value="('ival', 5177344, 5242880)"))  # 0x4f0000..0x500000 inside -> reject
    assert ok is False


# ---- interprocedural analyzer fixtures ----

def _interp(words, summaries=None):
    import m18_effective_address as A
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM); md.detail = True

    class FakeImg:
        regions = []
        def read(self, a, n):
            raise ValueError('no image')
    az = A.Analyzer(FakeImg())
    if summaries:
        az.summaries.update(summaries)
    data = b''.join(struct.pack('<I', w) for w in words)
    regs = {}
    last = None
    for off in range(0, len(data), 4):
        ins = next(md.disasm(data[off:off + 4], 0x200000 + off), None)
        if ins is None:
            continue
        ev = az.eff(ins, regs)
        if ev is not None:
            last = D.overlap(*ev)
        az.transfer(ins, regs)
    return last


def movw(rd, imm): return 0xe3000000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
def movt(rd, imm): return 0xe3400000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
def str_imm(rt, rn, off): return 0xe5800000 | (rn << 16) | (rt << 12) | (off & 0xfff)
def ldr_imm(rt, rn, off): return 0xe5900000 | (rn << 16) | (rt << 12) | (off & 0xfff)
def bl(cur, target): return 0xeb000000 | (((target - (cur + 8)) >> 2) & 0xffffff)


def test_argument_base_is_unknown_not_safe():
    # store through r0 (an argument) with no def -> UNKNOWN (not NO_OVERLAP)
    assert _interp([str_imm(1, 0, 0)]) == 'UNKNOWN'


def test_call_clobbers_caller_saved():
    # r0 = candidate ptr, then bl (unknown summary) clobbers r0, then store through r0 -> UNKNOWN
    prog = [movw(0, 0), movt(0, 0x4d), bl(0x200008, 0x300000), str_imm(1, 0, 0)]
    assert _interp(prog) == 'UNKNOWN'


def test_unknown_call_does_not_fabricate_return():
    # store through r0 after an unknown bl -> r0 is TOP -> UNKNOWN, never NO_OVERLAP
    assert _interp([bl(0x200000, 0x300000), str_imm(1, 0, 0)]) == 'UNKNOWN'


# ---- metamorphic properties (Gate 21): precision must not improve under weakening ----

def test_metamorphic_replacing_exact_arg_with_top_not_more_precise():
    exact = _interp([movw(0, 0), movt(0, 0x10), str_imm(1, 0, 0)])    # 0x100000 -> NO_OVERLAP
    top = _interp([str_imm(1, 0, 0)])                                  # unknown base -> UNKNOWN
    order = {'NO_OVERLAP': 0, 'OVERLAP': 1, 'MAY_OVERLAP': 2, 'UNKNOWN': 3, None: -1}
    assert order[top] >= order[exact]   # weakening to TOP is never MORE precise (never a lower/safer class)


def test_metamorphic_widening_interval_not_safer():
    narrow = D.overlap(D.exact(0x100000), 1)      # NO_OVERLAP
    wide = D.overlap(D.ival(0x100000, 0x500000), 1)  # spans candidate -> MAY_OVERLAP
    order = {'NO_OVERLAP': 0, 'OVERLAP': 1, 'MAY_OVERLAP': 2, 'UNKNOWN': 3}
    assert order[wide] >= order[narrow]   # widening never turns MAY/UNKNOWN into NO_OVERLAP


def test_mutation_immediate_into_candidate_flagged():
    # mutate the base constant so the access lands inside the candidate -> must flag OVERLAP, not NO_OVERLAP
    assert _interp([movw(0, 0), movt(0, 0x4d), str_imm(1, 0, 0)]) == 'OVERLAP'
