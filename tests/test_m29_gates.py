# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 host-tier tests: narrowed regions, the table-driven copy model and its hazard tests, the retained-interval census,
the stock-only write and function watches, and the command-dial half-cycle reasoning. No camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m29_tools import regions as R  # noqa: E402
from m29_tools import table_copy as T  # noqa: E402

PROV = DEV / 'reports/m29-prov'


# ---------------- Gate 1: regions ----------------
def test_regions_are_exact():
    assert R.RETAINED == (0x4D0000, 0x600000) and R.RETAINED[1] - R.RETAINED[0] == 0x130000 == 1_245_184
    assert R.EXCLUDED == (0x600000, 0x640000) and R.EXCLUDED[1] - R.EXCLUDED[0] == 0x40000 == 262_144
    assert R.RETIRED == (R.RETAINED[0], R.EXCLUDED[1])


@pytest.mark.parametrize('lo,hi,expect', [
    (0x600000, 0x640000, 'STOCK_COVERED_HAZARD'),     # the language bank itself
    (0x63FFFC, 0x640000, 'STOCK_COVERED_HAZARD'),
    (0x5FFFFC, 0x600000, 'OVERLAP_RETAINED'),         # last retained word
    (0x5FFFFE, 0x600002, 'OVERLAP_RETAINED'),         # straddles the new boundary: the retained side wins
    (0x4CFFFC, 0x4D0000, 'OUTSIDE'),
    (0x4CFFFE, 0x4D0002, 'OVERLAP_RETAINED'),
    (0x640000, 0x640004, 'OUTSIDE'),
])
def test_region_classification_never_calls_the_excluded_bank_safe(lo, hi, expect):
    assert R.classify(lo, hi) == expect
    assert T.region(lo, hi) == expect                  # the table model uses the same rule


# ---------------- Gate 2: table-driven copy ----------------
def _word_from(table):
    return lambda a: table.get(a, 0)


def test_table_model_reproduces_the_firmware_rows():
    t = json.loads((PROV / 'table_copy.json').read_text())
    s = t['summary']
    assert s['text_rows'] == 35 and s['text_regions'] == {'STOCK_COVERED_HAZARD': 35}
    assert s['text_destinations'] == ['0x600000-0x640000']
    assert s['font_regions'] == {'NOT_LOADED': 35}
    assert s['reader_calls_overlapping_retained'] == []
    assert all(r['blocks'] == 2 for r in t['text'])


def test_table_model_reads_the_live_image():
    from m25_tools.exec_units import load_units
    from m27_tools import witness_independent as W
    u = W.Units([(x.name, x.address, x.data) for x in load_units()])
    text = T.text_effects(u.word)
    assert [e['dest'] for e in text] == [['0x600000', '0x640000']] * 35
    i = u.ins(0x94e254)                                 # cmp r0,#0x22: 35 languages
    assert i.mnemonic == 'cmp' and i.operands[1].imm == 0x22


@pytest.mark.parametrize('dest,blocks,expect', [
    (0x600000, 2, 'STOCK_COVERED_HAZARD'),             # stock
    (0x5E0000, 1, 'OVERLAP_RETAINED'),                 # a patched row reaching the candidate's last block
    (0x5FF000, 1, 'OVERLAP_RETAINED'),                 # straddling 0x600000
    (0x4B0000, 1, 'OUTSIDE'),                          # ends exactly at 0x4D0000
    (0x4B0004, 1, 'OVERLAP_RETAINED'),                 # one word into the candidate
    (0x640000, 3, 'OUTSIDE'),
])
def test_patched_text_table_rows_are_classified(dest, blocks, expect):
    """Hazard test: a text-table row altered to another destination is caught when it reaches the candidate."""
    table = {}
    for index in range(T.LANGUAGES):
        row = T.TEXT_TABLE + 12 * index
        table[row], table[row + 4], table[row + 8] = 0x1700000 + 0x40000 * index, 2, 0x600000
    row = T.TEXT_TABLE + 12 * 7
    table[row + 4], table[row + 8] = blocks, dest
    effects = T.text_effects(_word_from(table))
    assert effects[7]['region'] == expect
    assert all(e['region'] == 'STOCK_COVERED_HAZARD' for i, e in enumerate(effects) if i != 7)


def test_enabled_font_row_into_the_candidate_is_caught():
    table = {T.FONT_MAP + 4 * i: 0 for i in range(T.LANGUAGES)}
    table.update({T.FONT_TABLE: 0x2100000, T.FONT_TABLE + 4: 1, T.FONT_TABLE + 8: 0x5F0000, T.FONT_TABLE + 12: 1})
    assert {e['region'] for e in T.font_effects(_word_from(table))} == {'OVERLAP_RETAINED'}
    table[T.FONT_TABLE + 12] = 0
    assert {e['region'] for e in T.font_effects(_word_from(table))} == {'NOT_LOADED'}


# ---------------- Gate 1: retained-interval census ----------------
def test_retained_census_monotonic_and_without_overlap():
    c = json.loads((PROV / 'retained_census.json').read_text())['populations']
    for pop in ('main', 'boot_overlays'):
        p = c[pop]
        assert p['control_reproduces_recorded'] is True
        assert p['retained']['definite'] == [] and p['retained']['may'] == []
        assert sum(p['retained']['site_classes'].values()) == p['sites']
        for k in p['transitions_control_to_retained']:
            a, b = k.split('->')
            assert (a, b) in {('NO_OVERLAP', 'NO_OVERLAP'), ('UNKNOWN', 'UNKNOWN'), ('UNKNOWN', 'NO_OVERLAP')}, k


# ---------------- Gates 4-5: stock-only watches ----------------
def test_stock_session_writes_nothing_in_the_retained_candidate():
    w = json.loads((PROV / 'watch-memory/watch.json').read_text())
    assert w['failure'] is None and w['memory']['violation'] is None
    assert w['memory']['retained_writes'] == 0
    excluded = w['memory']['write_bytes']['excluded']
    assert excluded == {'model-bus-write 0x600000': 0x20000, 'model-bus-write 0x620000': 0x20000}   # the NAND language bank, by DMA
    s = json.loads((PROV / 'sentinel/sentinel.json').read_text())
    assert [r['rows'][0]['changed_words'] for r in s['stages']] == [0, 0, 0]


def test_preservation_trace_records():
    """Emulator counterexample search on the callees that failed the structural audit. Agreement covers observed
    paths only; the test pins what was observed, it promotes nothing."""
    t = json.loads((PROV / 'preservation/trace.json').read_text())
    assert t['failure'] is None and t['watched_callees'] == 51
    assert t['comparisons'] > 0
    assert t['violation_count'] == len(t['violations'])
    h = json.loads((DEV / 'reports/m28-prov/held_sites.json').read_text())
    assert h['summary']['promoted'] == 0


def test_interval_switch_changes_classification_of_an_exact_access():
    """The census arms differ only in interval_domain's candidate. With TOP or wholly-outside bases the counts cannot
    change, so this pins that the switch itself works on an exact base in the excluded bank."""
    import interval_domain as D
    from m27_tools import oracle_v3
    key = {k: k for k in range(16)}
    regs = {1: D.exact(0x620000)}
    status, effs, _ = oracle_v3.decode(0xE5910000, 0x200000)          # ldr r0,[r1]
    out = {}
    for name, interval in (('retired', R.RETIRED), ('retained', R.RETAINED), ('excluded', R.EXCLUDED)):
        D.CAND_START, D.CAND_END = interval
        try:
            out[name] = oracle_v3.evaluate(effs[0], regs, key)[0]
        finally:
            D.CAND_START, D.CAND_END = R.RETIRED
    assert out == {'retired': 'OVERLAP', 'retained': 'NO_OVERLAP', 'excluded': 'OVERLAP'}


# ---------------- Gate 6: command dial ----------------
TRANSITIONS = [0, 1, 0, 0, 2, 0, 0, 0, 0, 0, 0, 2, 0, 0, 1, 0]


def _events(phases):
    return [TRANSITIONS[a * 4 + b] for a, b in zip(phases, phases[1:]) if TRANSITIONS[a * 4 + b]]


def test_firmware_table_emits_one_event_per_half_cycle_and_two_per_full_cycle():
    assert _events([3, 2, 0]) == [1] and _events([0, 1, 3]) == [1]            # one way, half cycles
    assert _events([3, 1, 0]) == [2] and _events([0, 2, 3]) == [2]            # the other way
    assert _events([3, 2, 0, 1, 3]) == [1, 1] and _events([3, 1, 0, 2, 3]) == [2, 2]   # a modeled full-cycle detent


def test_dial_directions_are_symmetric_in_the_recorded_probes():
    steps = {}
    for probe in ('dial1', 'dial2'):
        rows = json.loads((DEV / 'reports/qfn' / probe / 'run.json').read_text())['rows']
        for prev, cur in zip(rows, rows[1:]):
            steps.setdefault(cur['detents'], set()).add((prev['fsim'], cur['fsim']))
    assert set(steps) == {1, -1}                         # both directions exercised, opposite effects (M28 test)


def test_unresolved_values_resorted_by_region_all_unknown():
    d = json.loads((PROV / 'unresolved_regions.json').read_text())
    assert d['values'] == 83 and d['by_region'] == {'OVERLAP_RETAINED': 46, 'STOCK_COVERED_HAZARD': 37}
    assert all(r['status'] == 'UNKNOWN' for r in d['rows']) and d['dereferenced'] == 0
    assert d['reader_classes'] == {'UNRESOLVED': 3, 'PROVEN_NON_POINTER_INTERPROCEDURAL': 5}
    row = [r for r in d['rows'] if r['addr'] == '0x10bb480'][0]
    assert (row['value'], row['region'], row['reasons']) == ('0x5c3a41', 'OVERLAP_RETAINED', ['ADDRESS_ESCAPE'])
