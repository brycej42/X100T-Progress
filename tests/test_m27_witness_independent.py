# SPDX-License-Identifier: GPL-2.0-or-later
"""M27: adversarial tests for the independent witness checker (reports/m27_tools/witness_independent.py) and its
records over the 1,028 PENDING_WITNESS sites. Synthetic code lives at 0x200000; candidate [0x4D0000, 0x640000).
Every encoding is checked against Capstone in the test so a wrong opcode cannot pass silently. No camera."""
import json
import sys
from pathlib import Path

import capstone
import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
BASE = 0x200000
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)


def movw(r, v):
    return 0xE3000000 | (r << 12) | ((v >> 12) & 0xF) << 16 | (v & 0xFFF)


def movt(r, v):
    return 0xE3400000 | (r << 12) | ((v >> 12) & 0xF) << 16 | (v & 0xFFF)


def set_r1(v):
    return [movw(1, v & 0xFFFF), movt(1, v >> 16)]


def b_to(at, target):
    return 0xEA000000 | (((target - at - 8) // 4) & 0xFFFFFF)


NOP = 0xE1A00000
BX_LR = 0xE12FFF1E
OPS = {
    'ldr r0, [r1]': 0xE5910000, 'str r0, [r1]': 0xE5810000, 'strh r0, [r1]': 0xE1C100B0, 'ldrb r0, [r1]': 0xE5D10000,
    'vldr d0, [r1, #0x10]': 0xED910B04, 'ldr r0, [r1, #4]!': 0xE5B10004, 'stmdb r1, {r2, r3}': 0xE901000C,
    'mul r1, r2, r3': 0xE0010392, 'moveq r1, #0': 0x03A01000, 'blx r3': 0xE12FFF33, 'str r1, [sp]': 0xE58D1000,
    'ldr r1, [sp]': 0xE59D1000, 'ldr r1, [r2]': 0xE5921000, 'mov r4, r1': 0xE1A04001, 'ldr r0, [r4]': 0xE5940000,
    'ldr r0, [r1, #-4]': 0xE5110004,
}


def asm(text):
    w = OPS[text]
    i = next(MD.disasm(w.to_bytes(4, 'little'), 0))
    assert '%s %s' % (i.mnemonic, i.op_str) == text, (text, i.mnemonic, i.op_str)
    return w


def site_check(words, site_index, mode='strict', extra=()):
    """words: program at BASE (a bx lr is appended); site_index: index of the access; extra: further (addr, word)."""
    code = list(words) + [BX_LR]
    data = bytearray(b''.join(w.to_bytes(4, 'little') for w in code) + b'\0' * 64)
    for a, w in extra:
        data[a - BASE:a - BASE + 4] = w.to_bytes(4, 'little')
    units = W.Units([('t', BASE, bytes(data))])
    E = W.entry_set(units)
    return W.check(units, E, BASE + 4 * site_index, mode)[0]


@pytest.mark.parametrize('name,program,site,expect', [
    ('exact base, far from candidate', set_r1(0x100000) + ['ldr r0, [r1]'], 2, 'VERIFIED_NO_OVERLAP'),
    ('exact base inside candidate', set_r1(0x500000) + ['str r0, [r1]'], 2, 'VERIFIED_OVERLAP'),
    # boundaries: [lo, hi) against [0x4D0000, 0x640000)
    ('word ends exactly at the start', set_r1(0x4CFFFC) + ['str r0, [r1]'], 2, 'VERIFIED_NO_OVERLAP'),
    ('halfword crosses the start', set_r1(0x4CFFFF) + ['strh r0, [r1]'], 2, 'VERIFIED_OVERLAP'),
    ('byte at the last candidate byte', set_r1(0x63FFFF) + ['ldrb r0, [r1]'], 2, 'VERIFIED_OVERLAP'),
    ('word at the end, outside', set_r1(0x640000) + ['ldr r0, [r1]'], 2, 'VERIFIED_NO_OVERLAP'),
    ('negative offset into the candidate', set_r1(0x640002) + ['ldr r0, [r1, #-4]'], 2, 'VERIFIED_OVERLAP'),
    # VFP: offset addressing (v1's defect) reaches the candidate
    ('vldr offset reaches the candidate', set_r1(0x4CFFF0) + ['vldr d0, [r1, #0x10]'], 2, 'VERIFIED_OVERLAP'),
    # block transfers: decrement-before lays out below the base
    ('stmdb ends at the candidate start', set_r1(0x4D0000) + ['stmdb r1, {r2, r3}'], 2, 'VERIFIED_NO_OVERLAP'),
    ('stmdb reaches into the candidate', set_r1(0x4D0008) + ['stmdb r1, {r2, r3}'], 2, 'VERIFIED_OVERLAP'),
    # writeback, clobbers, conditional execution, calls, stack escape, aliasing
    ('writeback makes the base unknown', set_r1(0x100000) + ['ldr r0, [r1, #4]!', 'ldr r0, [r1]'], 3, 'UNVERIFIED:base_unknown'),
    ('unmodeled clobber', set_r1(0x100000) + ['mul r1, r2, r3', 'ldr r0, [r1]'], 3, 'UNVERIFIED:base_unknown'),
    ('conditional write', set_r1(0x100000) + ['moveq r1, #0', 'ldr r0, [r1]'], 3, 'UNVERIFIED:base_unknown'),
    ('indirect call, strict', set_r1(0x100000) + ['blx r3', 'ldr r0, [r1]'], 3, 'UNVERIFIED:base_unknown'),
    ('stack round trip is not followed', set_r1(0x100000) + ['str r1, [sp]', 'ldr r1, [sp]', 'ldr r0, [r1]'], 4,
     'UNVERIFIED:base_unknown'),
    ('aliasing load', ['ldr r1, [r2]', 'ldr r0, [r1]'], 1, 'UNVERIFIED:base_unknown'),
    ('copy is followed', set_r1(0x100000) + ['mov r4, r1', 'ldr r0, [r4]'], 3, 'VERIFIED_NO_OVERLAP'),
])
def test_checker_cases(name, program, site, expect):
    words = [asm(p) if isinstance(p, str) else p for p in program]
    assert site_check(words, site) == expect, name


def test_indirect_call_keeps_callee_saved_only_under_aapcs():
    words = set_r1(0x100000) + [asm('mov r4, r1'), asm('blx r3'), asm('ldr r0, [r4]')]
    assert site_check(words, 4, 'strict') == 'UNVERIFIED:base_unknown'
    assert site_check(words, 4, 'aapcs') == 'VERIFIED_NO_OVERLAP'
    words = set_r1(0x100000) + [asm('blx r3'), asm('ldr r0, [r1]')]                # r1 is caller-saved
    assert site_check(words, 3, 'aapcs') == 'UNVERIFIED:base_unknown'


def test_loop_head_or_branch_target_inside_the_window_cuts_it():
    """Control-flow uncertainty: a branch into the middle of the window (here from after the bx lr) starts the
    window there, so the base defined before it is unknown."""
    words = set_r1(0x100000) + [NOP, asm('ldr r0, [r1]')]
    assert site_check(words, 3) == 'VERIFIED_NO_OVERLAP'
    tail = BASE + 4 * 5
    assert site_check(words, 3, extra=[(tail, b_to(tail, BASE + 4 * 2))]) == 'UNVERIFIED:base_unknown'


def test_address_taken_constant_inside_the_window_cuts_it():
    words = set_r1(0x100000) + [NOP, asm('ldr r0, [r1]')]
    assert site_check(words, 3, extra=[(BASE + 4 * 6, BASE + 4 * 3)]) == 'UNVERIFIED:base_unknown'


def test_unconditional_transfer_before_the_site_cuts_the_window():
    words = set_r1(0x100000) + [BX_LR, asm('ldr r0, [r1]')]
    assert site_check(words, 3) == 'UNVERIFIED:base_unknown'


# ---------------- records ----------------
def _rec():
    return json.loads((DEV / 'reports/m27-prov/witness_independent.json').read_text())['populations']


def test_records_cover_every_pending_site_and_find_no_hazard():
    rec = _rec()
    pend = json.loads((DEV / 'reports/m26-prov/unk_to_no_pending_witness.json').read_text())['populations']
    for pop in ('main', 'boot_overlays'):
        assert [r['addr'] for r in rec[pop]['rows']] == pend[pop]['pending_addrs']
        assert rec[pop]['hazards'] == []


def test_records_promote_nothing_and_aapcs_only_corroborates():
    rec = _rec()
    assert rec['main']['promoted'] == [] and rec['boot_overlays']['promoted'] == []
    assert rec['main']['counts']['aapcs'] == {'UNVERIFIED:base_unknown': 602, 'VERIFIED_NO_OVERLAP': 223}
    assert rec['boot_overlays']['counts']['aapcs'] == {'UNVERIFIED:base_unknown': 125, 'VERIFIED_NO_OVERLAP': 78}


@pytest.mark.parametrize('word,name,lo,hi', [
    (0xE881000C, 'stmia r1', 0x4D0000, 0x4D0008), (0xE981000C, 'stmib r1', 0x4D0004, 0x4D000C),
    (0xE801000C, 'stmda r1', 0x4CFFFC, 0x4D0004), (0xE901000C, 'stmdb r1', 0x4CFFF8, 0x4D0000),
    (0xE92D000C, 'push', 0x4CFFF8, 0x4D0000), (0xE8BD000C, 'pop', 0x4D0000, 0x4D0008),
])
def test_oracle_v3_block_layout_and_the_v2_defect(word, name, lo, hi):
    from m26_tools import oracle_v2
    from m27_tools import oracle_v3
    regs = {1: 0x4D0000, 13: 0x4D0000}
    assert W.footprint_oracle(word, BASE, regs) == (lo, hi), name           # W uses oracle v3
    v2 = W.V
    try:
        W.V = oracle_v2
        v2_fp = W.footprint_oracle(word, BASE, regs)
    finally:
        W.V = oracle_v3
    assert v2_fp == (0x4D0000, 0x4D0008)                                    # v2: always increment-after from Rn


def test_m27_tracker_preserves_inventories_and_changes_no_status():
    a = json.loads((DEV / 'reports/m26-prov/fujimod_tracker_m26.json').read_text())
    b = json.loads((DEV / 'reports/m27-prov/fujimod_tracker_m27.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    c = b['counts_m27']
    assert (c['records'], c['legacy'], c['current'], c['legacy_features'], c['current_features']) == (186, 71, 115, 28, 56)
    assert c['current_feature_status'] == {'EMULATOR_ONLY': 3, 'NOT_IMPLEMENTED': 53}
    assert b['m27_status_changes'] == 0 and len(b['roadmap_m27']) == 9


def test_block_direction_fix_changes_no_census_class():
    """Controlled run: the M26 v2 arm is reproduced exactly (control), then oracle v3 changes 0 sites in both
    populations; the M26 safety-ledger counts therefore stand under the corrected block layout."""
    s = json.loads((DEV / 'reports/m27-prov/block_direction_summary.json').read_text())['populations']
    m26 = json.loads((DEV / 'reports/m26-prov/recount_summary.json').read_text())['populations']
    for pop in ('main', 'boot_overlays'):
        assert s[pop]['control_reproduces_m26_v2'] is True
        assert s[pop]['changed_sites'] == 0 and s[pop]['definite_v3'] == [] and s[pop]['may_v3'] == []
        assert s[pop]['v3']['site_classes'] == m26[pop]['v2']['site_classes']
