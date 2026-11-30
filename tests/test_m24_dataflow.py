# SPDX-License-Identifier: GPL-2.0-or-later
"""M24 Gate 6 host controls (HOST SYNTHETIC): ORACLE_ONLY data-as-code audit, candidate-literal data-flow
(no pointer uses), movw/movt construction classification, and negative/metamorphic controls for the new
analysis. No camera."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m20_tools', 'reports/m21_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import interval_domain as D
from m20_tools import arm_memory_oracle as O


# ---- Gate 1: ORACLE_ONLY audit ----
def test_oracle_only_is_mostly_data_as_code():
    p = DEV / 'reports/m24-prov/oracle_only_audit.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    assert d['total'] == 6417
    assert d['non_AL_fraction'] > 0.5          # majority non-AL condition => data-as-code


# ---- Gate 2: candidate-literal data-flow ----
def test_no_literal_loaded_as_pointer():
    p = DEV / 'reports/m24-prov/candidate_literals_dataflow.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    assert d['literal_occurrences'] == 94
    assert d['targeted_by_pc_load'] == 0
    # every movw/movt-constructed candidate value is a non-pointer use
    for u in d['movwmovt_construction_uses']:
        assert u['is_pointer'] is False


# ---- Gate 5: no unsound shrink ----
def test_points_to_claims_no_unsound_shrink():
    p = DEV / 'reports/m24-prov/points_to_dma.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    assert 'NONE' in d['bounded_points_to']['safe_shrink_this_milestone']


# ---- metamorphic: mutate a safe constant to span the boundary -> must flag ----
def test_metamorphic_constant_spanning_boundary_flags():
    assert D.overlap(('exact', 0x100000), 4) == 'NO_OVERLAP'       # safe below candidate
    assert D.overlap(('exact', 0x4d0000), 4) == 'OVERLAP'          # mutated onto candidate start
    assert D.overlap(('ival', 0x100000, 0x500000), 4) != 'NO_OVERLAP'  # widened to span


# ---- negative: a movw/movt-constructed candidate base USED as a store base is OVERLAP ----
def test_constructed_candidate_base_used_as_store_is_overlap():
    # synthetic: build 0x4d0004 via movw/movt then str -> effective address in candidate
    import capstone
    from capstone import arm
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM); md.detail = True
    import struct
    sys.path.insert(0, str(DEV / 'reports/m19_tools'))
    from m19_effective_address import Analyzer
    class FakeImg:
        regions = []
        def read(self, a, n): raise ValueError('none')
    az = Analyzer(FakeImg())
    prog = [0xe3004004, 0xe344d000 | 0, 0xe5804000]  # movw r4,#4 ; movt r4,#0x4d ; str r0,[r4]
    # build proper movt r4,#0x4d: 0xe3444d00? use helper encodings
    def movw(rd, imm): return 0xe3000000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    def movt(rd, imm): return 0xe3400000 | (rd << 12) | (imm & 0xfff) | ((imm & 0xf000) << 4)
    words = [movw(4, 0x0004), movt(4, 0x4d), 0xe5840000]  # str r0,[r4]
    regs = {}
    data = b''.join(struct.pack('<I', w) for w in words)
    last = None
    for o in range(0, len(data), 4):
        ins = next(md.disasm(data[o:o + 4], 0x200000 + o), None)
        ev = az.eff(ins, regs)
        if ev is not None:
            last = D.overlap(*ev)
        az.transfer(ins, regs)
    assert last == 'OVERLAP'


# ---- Gate 3: effect projection split stable ----
def test_effect_split_stable():
    p = DEV / 'reports/m23-prov/effect_records_summary.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    c = d['effect_classification']
    assert d['site_total'] == 645926 and d['effect_total'] == 4966142
    assert d['effect_definite_overlap'] == 0 and d['effect_may_overlap'] == 3
    assert c['NO_OVERLAP'] == 88544 and c['UNKNOWN'] == 4877595
