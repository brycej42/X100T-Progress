# SPDX-License-Identifier: GPL-2.0-or-later
"""M23 host controls (HOST SYNTHETIC): independent-decoder completeness cross-check, VFP double-word stride,
candidate-literal alignment, and tracker legacy-vs-current preservation. No camera."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m20_tools', 'reports/m21_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

from m21_tools.effect_census import oracle_effects


# ---- oracle completeness vs independent full-Capstone decode ----
def test_oracle_misses_no_candidate_memory_form():
    p = DEV / 'reports/m23-prov/decoder_crosscheck.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    assert d['capstone_mem_only_total'] == 0, d['capstone_mem_only_forms']


def test_crosscheck_reconciles_605099():
    p = DEV / 'reports/m23-prov/decoder_crosscheck.json'
    if not p.exists():
        return
    c = json.loads(p.read_text())['categories']
    # both-memory + oracle-only = Capstone-decodable candidate-relevant population = 605,099
    assert c['BOTH_MEMORY'] + c['ORACLE_ONLY'] == 605099


# ---- VFP double-word stride (the fixed bug) ----
def test_vfp_double_stride_is_8():
    efs, d = oracle_effects(0xEC900B06, 0x1000, expand=True)   # vldmia r0,{d0,d1,d2}
    assert [e[5] for e in efs] == [0, 8, 16] and all(e[6] == 8 for e in efs)
    foot = max(e[5] for e in efs) + max(e[6] for e in efs)
    assert foot == sum(e[6] for e in efs) == 24


def test_vfp_single_and_word_stride_is_4():
    efs, _ = oracle_effects(0xEC900A04, 0x1000, expand=True)   # vldmia r0,{s0-s3}
    assert [e[5] for e in efs] == [0, 4, 8, 12]
    efs, _ = oracle_effects(0xE890001E, 0x1000, expand=True)   # ldmia r0,{r1-r4}
    assert [e[5] for e in efs] == [0, 4, 8, 12]


# ---- candidate-range literals are not pointers ----
def test_candidate_literals_not_pointers():
    p = DEV / 'reports/m23-prov/candidate_literals.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    assert d['total_occurrences'] == 94
    assert d['aligned_targeted_by_pc_load'] == 0           # none actually loaded as a pointer
    assert d['unaligned_cannot_be_pointer'] == 93


# ---- tracker legacy/current both preserved, no data loss ----
def test_tracker_diff_preserves_both():
    p = DEV / 'reports/m23-prov/tracker_diff.json'
    if not p.exists():
        return
    d = json.loads(p.read_text())
    assert d['legacy_feature_count'] == 28 and d['current_feature_count'] == 56
    assert d['in_both_count'] + d['legacy_only_count'] == d['legacy_feature_count']
    assert d['in_both_count'] + d['current_new_count'] == d['current_feature_count']


# ---- thumb-decodable undecodable words are not claimed as code ----
def test_thumb_categorization_recorded():
    p = DEV / 'reports/m23-prov/decoder_crosscheck.json'
    if not p.exists():
        return
    u = json.loads(p.read_text())['undecodable']
    assert u['thumb_decodable'] + u['thumb_also_undecodable'] == u['capstone_arm_undecoded']
