# SPDX-License-Identifier: GPL-2.0-or-later
"""M22 Gate 2/6 host controls (HOST SYNTHETIC): effect-level conservation, one-to-many decomposition,
effect-level witness checking + corruption rejection, and monotonicity at effect granularity. No camera."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m19_tools', 'reports/m20_tools', 'reports/m21_tools',
          'reports/m22_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import interval_domain as D
from m21_tools.effect_census import oracle_effects, eval_effect, REG
from m22_tools.witness_checker_effect import EffectChecker
from x100t_dev import stock_image

IMG = stock_image.load('x100t-111')
CHK = EffectChecker(IMG)


def test_conservation_single_and_block():
    # single word: 1 effect width 4, footprint 4
    efs, d = oracle_effects(0xE5910004, 0x1000, expand=True)  # ldr r0,[r1,#4]
    assert len(efs) == 1 and efs[0][6] == 4
    # block of 3 words: 3 effects, offsets 0/4/8, widths 4; sum == footprint 12
    efs, d = oracle_effects(0xE890000E, 0x1000, expand=True)  # ldmia r0,{r1,r2,r3}
    assert len(efs) == 3
    width_sum = sum(e[6] for e in efs)
    footprint = max(e[5] for e in efs) + max(e[6] for e in efs)
    assert width_sum == footprint == 12


def test_block_child_offsets_stride_by_width():
    efs, d = oracle_effects(0xE890000E, 0x1000, expand=True)
    assert sorted(e[5] for e in efs) == [0, 4, 8]


def test_effect_level_overlap_sound():
    ef = (0, None, 0, 0, 'offset', 0, 4, 'STR', 'write')
    assert eval_effect(ef, {REG[0]: ('exact', 0x4cfffe)})[0] == 'OVERLAP'   # 4-byte write reaches candidate
    assert eval_effect(ef, {REG[0]: ('exact', 0x100000)})[0] == 'NO_OVERLAP'
    assert eval_effect(ef, {})[0] == 'UNKNOWN'                              # base TOP


def test_full_effect_census_zero_definite_conservation():
    import json
    p = DEV / 'reports/m22-prov/effect_records_summary.json'
    if not p.exists():
        return
    r = json.loads(p.read_text())
    assert r['effect_definite_overlap'] == 0
    assert r['conservation_ok'] is True and r['conservation_violations'] == 0
    if r['site_total'] > 600000:
        assert r['effect_may_overlap'] == 3
        assert r['site_total'] == 645926 and r['effect_total'] == 4966142


def _a_witness():
    import json
    p = DEV / 'reports/m22-prov/effect_witnesses.jsonl'
    return json.loads(p.read_text().splitlines()[0]) if p.exists() else None


def test_effect_witness_accepts_genuine():
    wt = _a_witness()
    if wt is None:
        return
    assert CHK.check(wt)[0]


def test_effect_witness_rejects_corruption():
    wt = _a_witness()
    if wt is None:
        return
    bad = dict(wt); bad['abstract_value'] = str(('exact', 0x4d0004))   # mutate into candidate
    assert not CHK.check(bad)[0]
    bad2 = dict(wt); bad2['abstract_value'] = str(('ival', 0x10, 0x3000000))  # widen to span
    assert not CHK.check(bad2)[0]
    bad3 = dict(wt); bad3['abstract_value'] = 'garbage'
    assert not CHK.check(bad3)[0]


def test_monotonic_weakening_never_safer():
    assert D.overlap(('exact', 0x100000), 4) == 'NO_OVERLAP'
    assert D.overlap(('top',), 4) == 'UNKNOWN'                       # weaken -> UNKNOWN, never NO_OVERLAP
    assert D.overlap(('ival', 0x100000, 0x500000), 4) != 'NO_OVERLAP'  # widen across candidate -> not safe
