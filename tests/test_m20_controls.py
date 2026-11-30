# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 Gates I/J host controls (HOST SYNTHETIC): witness-checker-v2 corruption rejection and monotonic
soundness (weakening knowledge never yields a stronger safety result). No camera."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m20_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import interval_domain as D
from m20_tools import arm_memory_oracle as O
from m20_tools.witness_checker_v2 import Checker
from x100t_dev import stock_image

IMG = stock_image.load('x100t-111')
CHK = Checker(IMG)


def _real_no_overlap_witness():
    """Find a genuine NO_OVERLAP witness: an A32 store with an EXACT base far outside the candidate."""
    for r in IMG.regions:
        if r.role not in ('resident', 'resident-module', 'kernel'):
            continue
        for off in range(0, min(len(r.data), 400000) - 3, 4):
            w = int.from_bytes(r.data[off:off + 4], 'little')
            d = O.decode_a32(w, addr=r.address + off)
            if d.is_memory and d.effects and d.effects[0].base_kind != 'base_pc' and d.effects[0].addr_mode != 'pc_relative_literal':
                e = d.effects[0]
                val = ('exact', 0x100000)   # below candidate start -> NO_OVERLAP
                if D.overlap(val, e.width * e.transfer_count) == 'NO_OVERLAP':
                    return dict(pc=hex(r.address + off), value=str(val), form=d.form,
                                footprint=e.width * e.transfer_count, outcome='NO_OVERLAP')
    raise AssertionError('no synthetic witness found')


def test_v2_accepts_genuine_witness():
    wt = _real_no_overlap_witness()
    ok, reason = CHK.check(wt)
    assert ok, reason


# ---- Gate I corruption mutators: each must be REJECTED ----
def test_reject_address_into_candidate():
    wt = _real_no_overlap_witness(); wt['value'] = str(('exact', 0x4d0004))
    assert not CHK.check(wt)[0]

def test_reject_widen_to_span_candidate():
    wt = _real_no_overlap_witness(); wt['value'] = str(('ival', 0x10, 0x3000000))
    assert not CHK.check(wt)[0]

def test_reject_corrupt_footprint():
    wt = _real_no_overlap_witness(); wt['footprint'] = wt['footprint'] + 7
    # footprint no longer matches the independent decode
    assert not CHK.check(wt)[0]

def test_reject_corrupt_pc_to_nonmemory():
    wt = _real_no_overlap_witness()
    # point at a word that is not a memory instruction: find a 'bl'/'mov' word address
    for r in IMG.regions:
        if r.role not in ('resident', 'resident-module', 'kernel'):
            continue
        for off in range(0, min(len(r.data), 200000) - 3, 4):
            w = int.from_bytes(r.data[off:off + 4], 'little')
            if not O.decode_a32(w).is_memory:
                wt['pc'] = hex(r.address + off)
                assert not CHK.check(wt)[0]
                return
    raise AssertionError('no non-memory word found')

def test_reject_unparseable_value():
    wt = _real_no_overlap_witness(); wt['value'] = 'not a tuple'
    assert not CHK.check(wt)[0]

def test_reject_boundary_corruption():
    # a value exactly at the candidate end-1 is OVERLAP, must be rejected as NO_OVERLAP witness
    wt = _real_no_overlap_witness(); wt['value'] = str(('exact', 0x63ffff))
    assert not CHK.check(wt)[0]


# ---- Gate J monotonicity: weakening never yields a stronger (safer) result ----
FORBIDDEN_TO = 'NO_OVERLAP'

def _ov(v, w=4):
    return D.overlap(v, w)

def test_exact_to_interval_to_top_never_safer():
    # a NO_OVERLAP exact, when weakened to an interval that includes the candidate, must not stay NO_OVERLAP
    assert _ov(('exact', 0x100000)) == 'NO_OVERLAP'
    assert _ov(('ival', 0x100000, 0x500000)) != 'NO_OVERLAP'   # now spans candidate -> not safe
    assert _ov(('top',)) == 'UNKNOWN'                           # fully weakened -> UNKNOWN, never NO_OVERLAP

def test_top_never_no_overlap():
    assert _ov(('top',)) != FORBIDDEN_TO

def test_larger_width_never_safer():
    # a base just below the candidate: width 1 is NO_OVERLAP, a larger width that reaches in must not stay safe
    assert _ov(('exact', 0x4cffff), 1) == 'NO_OVERLAP'
    assert _ov(('exact', 0x4cffff), 4) != 'NO_OVERLAP'          # footprint now enters candidate

def test_unknown_writer_never_promotes():
    # modeled: an object whose writer set is OPEN stays TOP -> UNKNOWN, never NO_OVERLAP
    assert _ov(('top',)) == 'UNKNOWN'


# ---- block-transfer footprint soundness ----
def test_block_footprint_conservative():
    # an LDM of 8 registers from a base just below the candidate must reach into it (not NO_OVERLAP)
    d = O.decode_a32(0xE89000FF)   # ldmia r0,{r0-r7}
    e = d.effects[0]
    assert e.transfer_count == 8 and e.footprint_bytes() == 32
    assert _ov(('exact', 0x4cffe8), e.footprint_bytes()) != 'NO_OVERLAP'
