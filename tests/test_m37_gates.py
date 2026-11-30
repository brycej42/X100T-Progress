# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 host tier: the section-table store scan (three methods) with positive and negative controls, the profile-reader
layout that SLOTS reads, the warp setup path, and the records check. No camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
from m37_tools import section_table_stores as S  # noqa: E402

PROV = DEV / 'reports/m37-prov'
B = 0x200000
FILL = [0xE12FFF1E] * 18


def unit(words):
    words = words + FILL[:max(0, 18 - len(words))]
    return W.Units([('t', B, b''.join(w.to_bytes(4, 'little') for w in words) + b'\0' * 64)])


def classify(words, getter=-1, lookup=-1):
    u = unit(words)
    site = [B + 4 * k for k in range(len(words)) if S.is_store(u.ins(B + 4 * k))][-1]
    return S.classify(u, W.entry_set(u), site, getter=getter, lookup=lookup)[0]


@pytest.fixture(scope='module')
def firmware():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


# ---------------- controls ----------------
@pytest.mark.parametrize('words,expected', [
    ([0xE3001080, 0xE340108A, 0xE5812000], 'KNOWN_IN_TABLE'),          # r1 = 0x8a0080; str r2, [r1]
    ([0xE3001080, 0xE344108A, 0xE5812000], 'KNOWN_IN_TABLE'),          # r1 = 0x408a0080 (alias)
    ([0xE30011A8, 0xE340108A, 0xE5812000], 'KNOWN_IN_TABLE'),          # r1 = 0x8a01a8 (F05's destination word)
    ([0xE3001000, 0xE340108A, 0xE5812000], 'KNOWN_POINTER_WORD'),      # r1 = 0x8a0000
    ([0xE3001000, 0xE340108B, 0xE5812000], 'KNOWN_OUTSIDE'),           # r1 = 0x8b0000
    ([0xE3001400, 0xE340108A, 0xE5812000], 'KNOWN_OUTSIDE'),           # r1 = 0x8a0400: past the unit
    ([0xE58D2004], 'STACK_RELATIVE'),                                   # str r2, [sp, #4]
    ([0xE5952000, 0xE5812000], 'UNKNOWN_BASE'),                         # ldr r2, [r5]; str r2, [r1]
])
def test_strict_controls(words, expected):
    assert classify(words) == expected


def test_lookup_result_store_is_table_derived():
    assert classify([0xEB00000E, 0xE5802004], lookup=B + 0x40) == 'TABLE_DERIVED'     # bl lookup; str r2, [r0, #4]


def test_load_through_getter_result_is_table_derived():
    """The defect found by this control: `ldr r0, [r0]` lost the base's mark."""
    assert classify([0xEB00000E, 0xE5900000, 0xE5802008], getter=B + 0x40) == 'TABLE_DERIVED'


def test_unrelated_call_result_is_not_table_derived():
    assert classify([0xEB00000E, 0xE5802004], lookup=B + 0x44) == 'UNKNOWN_BASE'


def test_method3_finds_the_boot_store(firmware):
    assert S.relaxed_marks(firmware, 0x1FA0) == {2: 'T'} and S.base_reg(firmware.ins(0x1FA0)) == 2
    assert W.window(firmware, W.entry_set(firmware), 0x1FA0) == 0x1FA0          # the strict window collapses there


# ---------------- records ----------------
def test_scan_results():
    d = json.loads((PROV / 'section_table_stores.json').read_text())
    assert d['store_sites'] == 606147 and d['special'] == []
    assert d['counts'] == {'STACK_RELATIVE': 75319, 'UNKNOWN_BASE': 490397, 'KNOWN_OUTSIDE': 40431}
    r = json.loads((PROV / 'section_table_stores_relaxed.json').read_text())
    assert r['unknown_base_examined'] == 490397
    assert [p['site'] for p in r['possible_table_alias']] == ['0x1fa0']
    assert r['window_collapse']['boot'] == {'sites': 835, 'zero_length_window': 434}


def test_boot_store_lands_in_the_structure_no_loader_reads():
    from m25_tools.exec_units import load_units
    st = [u for u in load_units(executable_only=False) if u.name == 'section_table'][0]
    w = lambda a: int.from_bytes(bytes(st.data)[a - st.address:a - st.address + 4], 'little')
    assert w(0x8A000C) == 0x408A0184                 # header word 3 -> boot writes [0x8A0184 + 4] = 0x8A0188
    assert (w(0x8A0000), w(0x8A0004), w(0x8A0008)) == (0x408A0040, 0x408A01A4, 0)
    assert w(0x8A01A8) == 0x1980000                  # F05's destination word, distinct from 0x8A0188


def test_profile_reader_layout(firmware):
    """SLOTS reads the bytes stock's profile reader returns for setting 0x193."""
    assert firmware.word(0x8A35D4 + 4 * (0x193 - 1)) == 0x8A5CF0
    assert firmware.word(0x8A5D14 + 8 - 0xC30) == 0xC97AE4
    ins = lambda a: '%s %s' % (firmware.ins(a).mnemonic, firmware.ins(a).op_str)
    assert ins(0x8A5D1C) == 'ldrbne r0, [r3, #0xf5a]' and ins(0x8A5D38) == 'ldrbne r0, [r0, #0xf7]'


def test_warp_setup_has_one_entry_and_a_table_branch(firmware):
    t = (PROV / 'warp_paths.txt').read_text()
    assert '0x97ee94 bl #0x97ea1c' in t and '0x97eea0 bl #0x97ed84' in t
    ins = lambda a: '%s %s' % (firmware.ins(a).mnemonic, firmware.ins(a).op_str)
    assert [ins(a) for a in (0x97ed50, 0x97ed54, 0x97ed58, 0x97ed5c)] == [
        'ldr r3, [r4, #0x48]', 'cmp r3, #0', 'movne r3, #4', 'moveq r3, #0']


def test_records_check():
    d = json.loads((PROV / 'records_check.json').read_text())
    assert d['m36_end'] == {'entries': 515, 'verified': 515}
    assert len(d['m35_end']['mismatches']) == 12 and d['m35_end']['all_mismatches_sealed_unchanged_in_m36']


def test_m37_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m36-prov/fujimod_tracker_m36.json').read_text())
    b = json.loads((DEV / 'reports/m37-prov/fujimod_tracker_m37.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m37']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4} and b['m37_status_changes'] == 0
