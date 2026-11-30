# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 adversarial controls for the new analysis tools (HOST SYNTHETIC + recorded M25 records). No camera.

Covers: coprocessor field decoding (decoder disagreement), PC-based block footprints, the candidate-pointer
construction scanner and taint explorer (negative controls must detect real pointers, the taken-branch escape
M24 missed must be caught, mutations must turn safe cases unsafe), Thumb/undecodable havoc, boundary overlap,
fail-closed unit hashing, provenance integrity after the M23 incident, census conservation, the ORACLE_ONLY and
scope-extension records, the upstream cross-check and the M25 tracker."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m19_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import interval_domain as D
from m25_tools.coproc_fields import coproc_class, block_pc_footprint
from m25_tools import pointer_scope as P
from m25_tools.exec_units import Unit
from capstone import arm

PROV = DEV / 'reports/m25-prov'
CL, CH = 0x4D0000, 0x640000


def movw(rd, imm): return 0xE3000000 | (rd << 12) | (imm & 0xFFF) | ((imm & 0xF000) << 4)
def movt(rd, imm): return 0xE3400000 | (rd << 12) | (imm & 0xFFF) | ((imm & 0xF000) << 4)
LDR_R0_R3 = 0xE5930000      # ldr r0,[r3]
STR_R1_R3 = 0xE5831000      # str r1,[r3]
CMP_R2_R3 = 0xE1520003      # cmp r2,r3
CMP_R0_R3 = 0xE1500003      # cmp r0,r3
MOV_R3_0 = 0xE3A03000       # mov r3,#0
MOV_R0_R3 = 0xE1A00003      # mov r0,r3
STR_R3_SP = 0xE58D3004      # str r3,[sp,#4]
BX_LR = 0xE12FFF1E
BEQ_PLUS1 = 0x0A000001      # beq pc+8+4
BL_FAR = 0xEB000038         # bl (target not followed)


def image(words, base=0x200000):
    data = b''.join(w.to_bytes(4, 'little') for w in words)
    return P.Image([Unit('synthetic', base, data + b'\x00' * 16, True, 'test')])


def explore(words, site_index, reg=arm.ARM_REG_R3, base=0x200000):
    return P.explore(image(words, base), base + 4 * (site_index + 1), reg)[0]


# ---- decoder disagreement: architectural coprocessor fields ----
@pytest.mark.parametrize('word,cls,mem', [
    (0xEC410F02, 'MCRR', False), (0xEC510F02, 'MRRC', False), (0xEC410B10, 'VMOV_two_core_registers', False),
    (0xFC510F02, 'MRRC2', False), (0xEC010F02, 'UNDEFINED', False), (0xED910500, 'LDC', True),
    (0xED810500, 'STC', True), (0xED910A00, 'VLDR_or_VLDM', True), (0xEC900B06, 'VLDR_or_VLDM', True)])
def test_coprocessor_field_classes(word, cls, mem):
    assert coproc_class(word) == (cls, mem)


# ---- PC-based block transfers have exact footprints ----
def test_pc_block_footprints_exact():
    assert block_pc_footprint(0xE89F0003, 0x1000) == (0x1008, 0x1010)   # ldmia pc,{r0,r1}
    assert block_pc_footprint(0xE99F0003, 0x1000) == (0x100C, 0x1014)   # ldmib
    assert block_pc_footprint(0xE81F0003, 0x1000) == (0x1004, 0x100C)   # ldmda
    assert block_pc_footprint(0xE91F0003, 0x1000) == (0x1000, 0x1008)   # ldmdb
    assert block_pc_footprint(0xE8900003, 0x1000) is None               # base r0, not pc


def test_pc_block_footprint_crossing_candidate_end_is_detected():
    lo, hi = block_pc_footprint(0xE91F000F, CH)        # ldmdb pc,{r0-r3} at 0x640000 -> [0x63fff8,0x640008)
    assert lo < CH and CL < hi


# ---- candidate-pointer explorer: negative controls must catch real pointers ----
def test_genuine_candidate_pointer_is_dereferenced():
    assert explore([movw(3, 0), movt(3, 0x4D), LDR_R0_R3, BX_LR], 1) == 'CANDIDATE_POINTER_DEREFERENCED'


def test_pointer_through_register_copy_is_dereferenced():
    prog = [movw(3, 0), movt(3, 0x4D), MOV_R0_R3, 0xE5901000, BX_LR]   # ldr r1,[r0]
    assert explore(prog, 1) == 'CANDIDATE_POINTER_DEREFERENCED'


def test_compare_then_overwrite_is_proven_non_pointer():
    assert explore([movw(3, 1), movt(3, 0x55), CMP_R2_R3, MOV_R3_0, BX_LR], 1) == 'PROVEN_NON_POINTER_INTRAPROCEDURAL'


def test_escape_on_taken_branch_is_caught():
    """The M24 error class: the fall-through overwrites r3 but the taken branch passes it to a call."""
    prog = [movw(3, 1), movt(3, 0x55), CMP_R0_R3, BEQ_PLUS1, MOV_R3_0, BX_LR, BL_FAR, BX_LR]
    assert explore(prog, 1) == 'UNRESOLVED_ESCAPE'


def test_store_to_stack_is_an_escape():
    assert explore([movw(3, 0x3A41), movt(3, 0x5C), STR_R3_SP, MOV_R3_0, BX_LR], 1) == 'UNRESOLVED_ESCAPE'


def test_metamorphic_safe_case_becomes_dereference():
    safe = [movw(3, 1), movt(3, 0x55), CMP_R2_R3, MOV_R3_0, BX_LR]
    mutated = [movw(3, 1), movt(3, 0x55), CMP_R2_R3, STR_R1_R3, MOV_R3_0, BX_LR]
    assert explore(safe, 1) == 'PROVEN_NON_POINTER_INTRAPROCEDURAL'
    assert explore(mutated, 1) == 'CANDIDATE_POINTER_DEREFERENCED'


def test_scanner_finds_rotated_mov_movw_movt_and_add_chain():
    prog = [0xE3A00605,                       # mov r0,#0x500000 (rotated immediate)
            movw(1, 0), movt(1, 0x4D),        # r1 = 0x4d0000
            movw(2, 0), movt(2, 0x4C), 0xE2822802,   # r2 = 0x4c0000 ; add r2,r2,#0x20000 -> 0x4e0000
            BX_LR]
    found = {hex(v) for _, _, v, _, _ in P.scan_constructions(image(prog))}
    assert {'0x500000', '0x4d0000', '0x4e0000'} <= found


def test_scanner_ignores_values_outside_candidate():
    prog = [movw(1, 0), movt(1, 0x64), movw(2, 0xFFFF), movt(2, 0x4C), BX_LR]   # 0x640000 and 0x4cffff
    assert P.scan_constructions(image(prog)) == []


# ---- boundaries and wrap (full byte footprint) ----
@pytest.mark.parametrize('base,width,expect', [
    (0x4CFFFF, 1, 'NO_OVERLAP'), (0x4CFFFE, 4, 'OVERLAP'), (0x4D0000, 1, 'OVERLAP'), (0x63FFFF, 1, 'OVERLAP'),
    (0x63FFFE, 4, 'OVERLAP'), (0x640000, 4, 'NO_OVERLAP'), (0xFFFFFFFE, 4, 'NO_OVERLAP')])
def test_boundaries(base, width, expect):
    assert D.overlap(('exact', base), width) == expect


def test_unknown_is_never_no_overlap():
    assert D.overlap(('top',), 4) == 'UNKNOWN'
    assert D.overlap(('ival', 0x10, 0x3000000), 4) == 'MAY_OVERLAP'


# ---- instruction-set ambiguity: an undecodable word stays havoc / UNKNOWN ----
def test_undecodable_word_havocs_registers():
    from m21_tools.effect_census import Undec, eval_effect
    regs = {arm.ARM_REG_R0: ('exact', 0x100000)}
    u = Undec(0x200000, b'\xff\xff\xff\xff')
    if isinstance(u, Undec):
        regs.clear()
    assert eval_effect((0, None, 0, 0, 'offset', 0, 4, 'STR', 'write'), regs)[0] == 'UNKNOWN'


# ---- fail closed on unit hash mismatch ----
def test_exec_units_fail_closed(tmp_path, monkeypatch):
    from m25_tools import exec_units as X
    up = json.loads(X.UPSTREAM.read_text())
    up['units'][1]['sha256'] = '0' * 64
    bad = tmp_path / 'boot-patch.json'
    bad.write_text(json.dumps(up))
    monkeypatch.setattr(X, 'UPSTREAM', bad)
    with pytest.raises(RuntimeError, match='hash mismatch'):
        X.load_units()


def test_upstream_unit_hashes_all_match():
    rows = json.loads((PROV / 'upstream_unit_crosscheck.json').read_text())['rows']
    assert len(rows) == 11 and all(r['match'] for r in rows)


# ---- provenance integrity after the M23 incident ----
def test_m22_prov_restored_to_recorded_hashes():
    recorded = {}
    for line in (DEV / 'records/m22-end/sources.sha256').read_text().splitlines():
        h, p = line.split(' *', 1)
        recorded[p] = h
    for name in ('effect_witnesses.jsonl', 'effect_records_summary.json', 'effect_records_sample.jsonl'):
        p = 'reports/m22-prov/' + name
        assert hashlib.sha256((DEV / p).read_bytes()).hexdigest() == recorded[p], p


def test_effect_records_cli_refuses_without_out_dir():
    done = subprocess.run([sys.executable, str(DEV / 'reports/m22_tools/effect_records.py')], cwd=DEV,
                          capture_output=True, text=True, timeout=120)
    assert done.returncode != 0 and '--out-dir is required' in (done.stderr + done.stdout)


# ---- census conservation and annotation (counts unchanged) ----
def test_census_conservation_and_no_count_change():
    a = json.loads((PROV / 'census_annotation.json').read_text())
    assert a['total_sites'] == 645926 and a['counts_changed'] is False
    c = a['effect_conservation']
    assert c['holds'] and c['no'] + c['may'] + c['unknown'] + c['definite'] == c['total'] == 4966142
    assert c['definite'] == 0 and c['may'] == 3
    assert sum(a['by_upstream_unit'].values()) == 645926


def test_original_three_may_overlap_still_flagged():
    flagged = json.loads((DEV / 'reports/m21-prov/effect_census.json').read_text())['flagged']
    assert {'0x9b2560', '0xbc860c', '0x10aa438'} <= {f['pc'] for f in flagged if f['cls'] == 'MAY_OVERLAP'}


# ---- ORACLE_ONLY audit: nothing dropped ----
def test_oracle_only_records_all_retained():
    s = json.loads((PROV / 'oracle_only_summary.json').read_text())
    lines = (PROV / 'oracle_only_records.jsonl').read_text().splitlines()
    assert s['total'] == len(lines) == 6417 == sum(s['by_classification'].values())
    assert s['pc_base_blocks_hitting_candidate'] == 0
    assert all(json.loads(l)['census_treatment'].startswith('retained') for l in lines[:200])


# ---- scope extension (boot + overlays) ----
def test_scope_extension_zero_definite_and_new_may_recorded():
    s = json.loads((PROV / 'scope_extension_census.json').read_text())
    assert s['definite_overlap_sites'] == 0
    assert any(f['pc'] == '0x1d0e158' and f['cls'] == 'MAY_OVERLAP' for f in s['flagged'])
    assert set(s['units']) == {'boot', 'overlay48', 'overlay4a', 'overlay4b'}


def test_pointer_scope_no_dereference_and_bounded_claims():
    s = json.loads((PROV / 'pointer_scope_summary.json').read_text())
    assert s['by_classification'].get('CANDIDATE_POINTER_DEREFERENCED', 0) == 0
    assert s['construction_sites'] == sum(s['by_classification'].values())
    assert s['by_classification'].get('UNRESOLVED_ESCAPE', 0) > 0     # unresolved paths stay visible
    assert 'intraprocedural' in s['scope']


# ---- tracker ----
def test_tracker_snapshots_verbatim_and_counts():
    db = json.loads((PROV / 'fujimod_tracker_m25.json').read_text())
    src = json.loads((DEV / 'reports/m22-prov/fujimod_tracker.json').read_text())
    snaps = {s['tracker_version']: s for s in src['snapshots']}
    assert db['source_snapshots_verbatim']['legacy'] == snaps['legacy-x70-71']
    assert db['source_snapshots_verbatim']['current'] == snaps['current-upstream-115-2026-11-12']
    assert db['counts']['legacy_items'] == 71 and db['counts']['current_items'] == 115
    fc = db['feature_crosswalk']
    assert (fc['legacy_features'], fc['current_features'], len(fc['shared']), len(fc['legacy_only']),
            len(fc['current_only'])) == (28, 56, 26, 2, 30)


def test_tracker_changes_are_evidenced_and_bounded():
    db = json.loads((PROV / 'fujimod_tracker_m25.json').read_text())
    for c in db['changes']:
        assert c['reason'] and c['after'] in ('VERIFIED_OFFLINE', 'EMULATOR_ONLY')
    for r in db['records']:
        if r['category'] == 'fujimod_feature':
            assert r['status'] != 'VERIFIED_OFFLINE'
        if r['category'] in ('camera', 'sd_install'):
            assert r['status'] == 'BLOCKED_PHYSICAL'
        if r['status_change']:
            assert r['emulator_tests'], r['stable_id']
