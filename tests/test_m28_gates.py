# SPDX-License-Identifier: GPL-2.0-or-later
"""M28 host-tier tests: callee-save audit, held-site table, MMIO census and the language-bank hazard, the command-dial
decoder data, adversarial and metamorphic checker cases. Every encoding is checked against Capstone. No camera."""
import json
import struct
import sys
from pathlib import Path

import capstone
import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
from m28_tools.callee_save import Auditor  # noqa: E402

PROV = DEV / 'reports/m28-prov'
BASE = 0x200000
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
OPS = {
    'push {r4, lr}': 0xE92D4010, 'pop {r4, pc}': 0xE8BD8010, 'pop {r5, pc}': 0xE8BD8020, 'mov r4, #1': 0xE3A04001,
    'mov r0, #1': 0xE3A00001, 'bx lr': 0xE12FFF1E, 'sub sp, sp, #8': 0xE24DD008, 'str r0, [sp]': 0xE58D0000,
    'blx r3': 0xE12FFF33, 'cmp r0, #1': 0xE3500001, 'ldrls pc, [pc, r0, lsl #2]': 0x979FF100, 'svc #0': 0xEF000000,
    'ldr r0, [r1]': 0xE5910000, 'ldr r1, [pc]': 0xE59F1000, 'str r0, [sp, #8]': 0xE58D0008,
}


def asm(text):
    w = OPS[text]
    i = next(MD.disasm(w.to_bytes(4, 'little'), 0))
    assert '%s %s' % (i.mnemonic, i.op_str) == text, (text, i.mnemonic, i.op_str)
    return w


def b_to(at, target, link=False):
    return (0xEB000000 if link else 0xEA000000) | (((target - at - 8) // 4) & 0xFFFFFF)


def units_of(words, extra=()):
    data = bytearray(b''.join((asm(w) if isinstance(w, str) else w).to_bytes(4, 'little') for w in words) + b'\0' * 64)
    for a, w in extra:
        data[a - BASE:a - BASE + 4] = w.to_bytes(4, 'little')
    return W.Units([('t', BASE, bytes(data))])


# ---------------- Gate 1: callee-save audit ----------------
@pytest.mark.parametrize('name,words,ok,why', [
    ('push/pop frame', ['push {r4, lr}', 'mov r4, #1', 'pop {r4, pc}'], True, 'ok'),
    ('leaf', ['mov r0, #1', 'bx lr'], True, 'ok'),
    ('unsaved callee-saved write', ['mov r4, #1', 'bx lr'], False, 'writes r4'),
    ('pop does not undo push', ['push {r4, lr}', 'pop {r5, pc}'], False, 'does not undo'),
    ('sp imbalance at return', ['push {r4, lr}', 'sub sp, sp, #8', 'pop {r4, pc}'], False, 'different sp'),
    ('store into a save slot', ['push {r4, lr}', 'str r0, [sp]', 'pop {r4, pc}'], False, 'save slot'),
    ('local store below the frame is fine', ['push {r4, lr}', 'sub sp, sp, #8', 'str r0, [sp]', OPS['mov r0, #1'], 0xE28DD008, 'pop {r4, pc}'], True, 'ok'),
    ('store reaching up into the save area', ['push {r4, lr}', 'sub sp, sp, #8', 'str r0, [sp, #8]', 0xE28DD008, 'pop {r4, pc}'], False, 'save slot'),
    ('indirect call', ['push {r4, lr}', 'blx r3', 'pop {r4, pc}'], False, 'indirect call'),
    ('supervisor call', ['svc #0', 'bx lr'], False, 'svc'),
])
def test_callee_save_rules(name, words, ok, why):
    got = Auditor(units_of(words)).check(BASE)
    assert got[0] is ok and why in got[1], (name, got)


def test_bounded_switch_followed_and_unbounded_refused():
    # cmp r0,#1 ; ldrls pc,[pc,r0,lsl#2] ; b end ; .word t0 ; .word t1 ; t0: bx lr ; t1: bx lr ; end: bx lr
    t0, t1, end = BASE + 20, BASE + 24, BASE + 28
    words = ['cmp r0, #1', 'ldrls pc, [pc, r0, lsl #2]', b_to(BASE + 8, end), t0, t1, 'bx lr', 'bx lr', 'bx lr']
    assert Auditor(units_of(words)).check(BASE) == (True, 'ok')
    words[0] = 'mov r0, #1'                                   # no bound
    assert 'computed pc write' in Auditor(units_of(words)).check(BASE)[1]


def test_nested_failure_propagates_and_recursion_fails():
    # f: push ; bl g ; pop   g: mov r4,#1 ; bx lr
    words = ['push {r4, lr}', b_to(BASE + 4, BASE + 12, link=True), 'pop {r4, pc}', 'mov r4, #1', 'bx lr']
    ok, why = Auditor(units_of(words)).check(BASE)
    assert not ok and 'callee 0x20000c fails' in why
    words = ['push {r4, lr}', b_to(BASE + 4, BASE, link=True), 'pop {r4, pc}']
    assert 'recursion' in Auditor(units_of(words)).check(BASE)[1]


def test_held_site_table_reproduces_m27_and_promotes_nothing():
    h = json.loads((PROV / 'held_sites.json').read_text())
    s = h['summary']
    assert s['sites'] == 1028 and s['promoted'] == 0 and s['differences_from_m27'] == 0
    assert s['flags'] == {'boot_overlays/AAPCS_CONFIRMED': 78, 'boot_overlays/CALLEES_STRUCTURALLY_PRESERVE': 61,
                          'boot_overlays/CALLEE_UNCHECKED': 17, 'boot_overlays/NONE': 125, 'main/AAPCS_CONFIRMED': 223,
                          'main/CALLEES_STRUCTURALLY_PRESERVE': 123, 'main/CALLEE_UNCHECKED': 100, 'main/NONE': 602}
    assert all(r['ledger'] == 'UNKNOWN' for r in h['rows'])
    assert all(('AAPCS_CONFIRMED' in r['flags']) == (r['aapcs'] == 'VERIFIED_NO_OVERLAP') for r in h['rows'])
    assert not any(r['strict'] == 'VERIFIED_NO_OVERLAP' for r in h['rows'])


def test_svc_is_a_call_for_the_strict_checker():
    words = [0xE3001000, 0xE3401010, 'svc #0', 'ldr r0, [r1]']     # r1 = 0x100000 ; svc ; ldr r0,[r1]
    u = units_of(words + ['bx lr'])
    E = W.entry_set(u)
    assert W.check(u, E, BASE + 12, 'strict')[0] == 'UNVERIFIED:base_unknown'
    assert W.check(u, E, BASE + 12, 'aapcs')[0] == 'UNVERIFIED:base_unknown'     # r1 is caller-saved


# ---------------- Gate 2: memory writers ----------------
def test_language_bank_hazard_is_recorded_from_firmware():
    from m25_tools.exec_units import load_units
    u = W.Units([(x.name, x.address, x.data) for x in load_units()])
    rows = [[u.word(a + 4 * k) for k in range(3)] for a in range(0xaecfb0, 0xaed178, 12)]
    assert sum(1 for r in rows if r[1] == 0x600000) == 35
    i = u.ins(0x94e2f4)
    assert i.mnemonic == 'bl' and i.operands[0].imm == 0x94cd3c
    h = json.loads((PROV / 'hazard_language_bank.json').read_text())
    assert h['static']['rows_to_0x600000'] == 35 and h['emulator']['candidate_pages_nonzero'] == 64


def test_mmio_census_sees_sd0_and_no_constant_candidate_dma_target():
    c = json.loads((PROV / 'mmio_census.json').read_text())
    assert c['pages']['0xfff50000']['reads'] > 0 and 'section4' in c['pages']['0xfff50000']['units']
    assert c['candidate_address_to_mmio'] == []


def test_sd0_present_state_read_is_an_mvn_construction():
    from m25_tools.exec_units import load_units
    u = W.Units([(x.name, x.address, x.data) for x in load_units()])
    regs = {}
    for a in (0x97db50,):
        W.step(u, u.ins(a), regs, 'strict', u.unit_of(a))
    assert W.footprint_capstone(u.ins(0x97db54), regs) == (0xFFF50024, 0xFFF50028)


# ---------------- Gate 4: command-dial decoder data ----------------
TRANSITIONS = [0, 1, 0, 0, 2, 0, 0, 0, 0, 0, 0, 2, 0, 0, 1, 0]


def test_command_dial_descriptor_and_transition_table():
    from m25_tools.exec_units import load_units
    units = load_units(executable_only=False)
    u = W.Units([(x.name, x.address, x.data) for x in units])
    assert [u.word(0xb66be4 + 4 * k) for k in range(7)] == [0x30008, 0x30009, 1, 4, 0xb66c3c, 0, 0x945d20]
    table = struct.pack('<4I', *[u.word(0xb66c3c + 4 * k) for k in range(4)])
    assert list(table) == TRANSITIONS
    assert sum(x.data.count(bytes(TRANSITIONS)) for x in units) == 1          # unique in the image
    up = json.loads((DEV / 'reports/m27-prov/upstream/files/fujimod-b9a50e66-catalog_firmware_x100t_1.11_control-ids.generated.json').read_text())
    found = {}

    def walk(o):
        if isinstance(o, dict):
            if o.get('id') in ('encoder-43', 'encoder-44'):
                found[o['id']] = o['electrical']
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(up)
    assert found['encoder-43']['transitions'] == TRANSITIONS == found['encoder-44']['transitions']
    assert found['encoder-43']['guard'] == 0x945d20


# ---------------- Gate 5 / 6: adversarial and metamorphic ----------------
def _site(words, index):
    u = units_of(list(words) + ['bx lr'])
    return W.check(u, W.entry_set(u), BASE + 4 * index)[0]


def test_unresolved_value_0x5c3a41_used_as_a_base_is_an_overlap():
    words = [0xE3031A41, 0xE340105C, 'ldr r0, [r1]']                  # movw r1,#0x3a41 ; movt r1,#0x5c
    assert _site(words, 2) == 'VERIFIED_OVERLAP'


def test_metamorphic_boundary_shift():
    words = [0xE30F1FFC, 0xE340104C, 'ldr r0, [r1]']                 # r1 = 0x4CFFFC
    assert _site(words, 2) == 'VERIFIED_NO_OVERLAP'
    old = W.C0
    try:
        W.C0 = 0x4CFFFC                                               # move the boundary under the access
        assert _site(words, 2) == 'VERIFIED_OVERLAP'
        W.C0 = 0x4CFFF8
        words2 = [0xE30F1FF8, 0xE340104C, 'ldr r0, [r1]']             # shift access and boundary together
        assert _site(words2, 2) == 'VERIFIED_OVERLAP'
    finally:
        W.C0 = old


def test_mutated_literal_changes_the_class():
    # ldr r1,[pc] (reads its address + 8, i.e. the word after the next) ; ldr r0,[r1] ; .word LIT
    for lit, expect in ((0x100000, 'VERIFIED_NO_OVERLAP'), (0x500000, 'VERIFIED_OVERLAP'), (0x63FFFE, 'VERIFIED_OVERLAP')):
        u = units_of(['ldr r1, [pc]', 'ldr r0, [r1]', lit])
        assert W.check(u, W.entry_set(u), BASE + 4)[0] == expect


def test_unresolved_value_table():
    t = json.loads((PROV / 'unresolved_values.json').read_text())
    s = t['summary']
    assert s['sites'] == 83 and s['dereferenced'] == 0 and s['promoted'] == 0
    assert all(r['status'] == 'UNKNOWN' and r['dereferenced'] == 'No' for r in t['rows'])
    row = [r for r in t['rows'] if r['addr'] == '0x10bb480'][0]
    assert row['reasons'] == ['ADDRESS_ESCAPE']


def test_exact_readers_of_stored_values_dereference_nothing():
    f = json.loads((PROV / 'follow_readers.json').read_text())
    assert f['readers'] == 8 and f['classes'] == {'UNRESOLVED': 3, 'PROVEN_NON_POINTER_INTERPROCEDURAL': 5}
    assert not any(r['result'] == 'CANDIDATE_POINTER_DEREFERENCED' for r in f['rows'])


def test_m28_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m27-prov/fujimod_tracker_m27.json').read_text())
    b = json.loads((PROV / 'fujimod_tracker_m28.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m28'] == {'records': 186, 'current_feature_status': {'NOT_IMPLEMENTED': 53, 'EMULATOR_ONLY': 3}}
    hf = [r for r in b['records'] if r['original_text'] == 'hide-films']
    assert hf and all(r['status'] == 'NOT_IMPLEMENTED' for r in hf)
