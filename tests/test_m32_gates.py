# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 host-tier tests: the strict flash ledger (v2) and the defect it corrects, the boundary classifier of the full-range
watch, edge-block mutations, the DMA map record, and pointer/ABI mutation controls. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
from m30_tools.nand_model import BLOCK, arg_at, effect  # noqa: E402
from m32_tools import flash_ledger_strict as S  # noqa: E402

PROV = DEV / 'reports/m32-prov'
BASE = 0x200000


@pytest.fixture(scope='module')
def units():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


@pytest.fixture(scope='module')
def entries(units):
    return W.entry_set(units)


@pytest.fixture(scope='module')
def sites():
    calls = json.loads((DEV / 'reports/m29-prov/table_copy.json').read_text())['reader_calls']
    return [(int(c['site'], 16), int(c['callee'], 16)) for c in calls]


def synthetic(words):
    return W.Units([('t', BASE, b''.join(w.to_bytes(4, 'little') for w in words) + b'\0' * 64)])


# ---------------- Gate 2: strict ledger ----------------
def test_strict_ledger_counts_and_changes():
    d = json.loads((PROV / 'flash_ledger_strict.json').read_text())
    assert d['sites'] == 24 == sum(d['counts'].values())
    assert d['counts'] == {'WRAPPER': 1, 'UNKNOWN': 12, 'EXACT': 6, 'BOUNDED_OUTSIDE': 1, 'TABLE_ROWS_DISABLED': 1,
                           'LANGUAGE_BANK': 1, 'FONT_BANK': 1, 'FIXED_OTHER': 1}
    assert d['changed'] == [{'id': 'F03', 'site': '0x94d3cc', 'm31': 'EXACT', 'm32': 'UNKNOWN'},
                            {'id': 'F10', 'site': '0x94decc', 'm31': 'EXACT', 'm32': 'BOUNDED_OUTSIDE'}]
    assert 'OVERLAP_RETAINED' not in d['counts']


def test_strict_ledger_rebuild_matches_the_record(units, entries, sites):
    rebuilt = S.build(units, entries, sites)
    rec = json.loads((PROV / 'flash_ledger_strict.json').read_text())['ledger']
    assert [r['m32'] for r in rebuilt] == [r['m32'] for r in rec]


def test_every_exact_site_has_its_value_in_r2_at_the_call(units, entries):
    rec = json.loads((PROV / 'flash_ledger_strict.json').read_text())['ledger']
    exact = [r for r in rec if r['m32'] == 'EXACT']
    assert len(exact) == 6
    for r in exact:
        assert arg_at(units, entries, int(r['site'], 16), 2) == int(r['strict_r2'], 16)


def test_value_that_must_survive_a_call_is_not_exact():
    """The F03 shape: r4 built by movw/movt, a call, then mov r2, r4. A nearby-constant search finds the value; the strict
    evaluator must not, because the callee may write r4."""
    words = [0xE3044000, 0xE344449C,          # movw r4,#0x4000 ; movt r4,#0x449c
             0xEB000004,                      # bl BASE+0x20
             0xE1A02004,                      # mov r2, r4
             0xEB000002,                      # bl BASE+0x20
             0xE12FFF1E, 0xE12FFF1E, 0xE12FFF1E, 0xE3A04001, 0xE12FFF1E]
    u = synthetic(words)
    site = BASE + 16
    assert arg_at(u, W.entry_set(u), site, 2) is None
    near = {(u.ins(a + 4).operands[1].imm << 16) | u.ins(a).operands[1].imm for a in range(BASE, site, 4)
            if u.ins(a).mnemonic == 'movw' and u.ins(a + 4).mnemonic == 'movt'}
    assert 0x449c4000 in near                  # the M31 test accepted exactly this


def test_f03_callees_fail_the_callee_save_audit(units):
    from m28_tools.callee_save import Auditor
    a = Auditor(units)
    assert not a.check(0x951ffc)[0] and not a.check(0x42190)[0]


def test_f10_bound_reads_the_instructions(units):
    assert S.bounded(units, 0x94decc) == ('OUTSIDE', ['0xc60000', '0xc90000'])
    assert 0x94deb8 in W.entry_set(units)                       # the branch target that splits movw from movt


def test_f10_bound_refuses_a_changed_instruction(units):
    from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    md.detail = True

    class Patched:
        def ins(self, a):
            if a == 0x94deb8:
                return next(md.disasm((0xE340405C).to_bytes(4, 'little'), a))      # movt r4, #0x5c
            return units.ins(a)
    assert S.bounded(Patched(), 0x94decc) is None


# ---------------- Gates 1 and 4: watch classification and edge blocks ----------------
def test_full_range_classifier_counts_straddles_as_candidate():
    from m32_tools.scenarios_full import region
    assert region(0x4CFFFC, 0x4D0004) == 'CANDIDATE'
    assert region(0x5FFFFC, 0x600004) == 'CANDIDATE'
    assert region(0x4B0000, 0x4D0000) == 'EDGE_BELOW'
    assert region(0x600000, 0x620000) == 'BANK'
    assert region(0x640000, 0x660000) == 'EDGE_ABOVE'
    assert region(0x4D0000, 0x4D0001) == region(0x5FFFFF, 0x600000) == 'CANDIDATE'


def test_edge_block_one_byte_longer_overlaps():
    assert effect(0x4B0000, BLOCK)[0] == 'OUTSIDE'
    assert effect(0x4B0000, BLOCK + 1)[0] == 'OVERLAP_RETAINED'
    assert effect(0x4B0000, 2 * BLOCK)[0] == 'OVERLAP_RETAINED'


@pytest.mark.parametrize('base,length,expected', [
    (0x4C0000, 0x10000, 'OUTSIDE'), (0x4C0000, 0x10001, 'OVERLAP_RETAINED'), (0x5F0000, 0x10, 'OVERLAP_RETAINED'),
    (0x600000, 0x40000, 'STOCK_COVERED_HAZARD'), (0x5FFFF0, 0x20, 'OVERLAP_RETAINED'),
    (0x40000000 | 0x4C0000, 0x10001, 'OVERLAP_RETAINED')])
def test_safe_base_mutated_to_span_the_boundary(base, length, expected):
    assert effect(base, length)[0] == expected


# ---------------- Gate 3: DMA ----------------
def test_dma_maps_cover_the_candidate():
    d = json.loads((PROV / 'dma_masters.json').read_text())
    assert {m['id'] for m in d['dma_mappings'] if m['covers_candidate']} == {'dma-map-01', 'dma-map-02'}
    assert {b['id'] for b in d['dma_blocks']} == {'memory-dma', 'memory-dma-1', 'audio-dma'}


# ---------------- Gate 5: pointer and ABI mutations ----------------
def test_the_46_stay_as_recorded():
    rows = json.loads((DEV / 'reports/m30-prov/values_46.json').read_text())['rows']
    act = [r for r in rows if r['m29_region'] == 'OVERLAP_RETAINED']
    assert Counter(r['status'] for r in act) == {'UNKNOWN': 44, 'PROVEN_NON_POINTER_EXPLORED': 1, 'UNSAFE_ESCAPE': 1}


def test_aapcs_only_witness_with_clobbering_callee_is_refused():
    """A load whose base must survive a call is VERIFIED only by assuming AAPCS; STRICT must not verify it."""
    words = [0xE3004000, 0xE340405C,          # r4 = 0x5c0000
             0xEB000002,                      # bl BASE+0x18 (writes r4)
             0xE5940000,                      # ldr r0, [r4]
             0xE12FFF1E, 0xE12FFF1E, 0xE3A04000, 0xE12FFF1E]
    u = synthetic(words)
    assert W.check(u, W.entry_set(u), BASE + 12)[0] != 'VERIFIED_OVERLAP'


def test_positive_counterparts_without_the_call():
    """Same shapes with the call replaced by nop: the strict tools must resolve them, so the negatives above are meaningful."""
    u = synthetic([0xE3044000, 0xE344449C, 0xE320F000, 0xE1A02004, 0xEB000002, 0xE12FFF1E, 0xE12FFF1E])
    assert arg_at(u, W.entry_set(u), BASE + 16, 2) == 0x449c4000
    u = synthetic([0xE3004000, 0xE340405C, 0xE320F000, 0xE5940000, 0xE12FFF1E])
    assert W.check(u, W.entry_set(u), BASE + 12)[0] == 'VERIFIED_OVERLAP'
