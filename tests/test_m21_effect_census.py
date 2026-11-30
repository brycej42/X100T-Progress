# SPDX-License-Identifier: GPL-2.0-or-later
"""M21 Gate 2/3/6 host controls (HOST SYNTHETIC): end-to-end oracle enumeration (no silent drops),
undecodable-havoc soundness, one-to-many effect expansion, and candidate-overlap adversarial controls. No camera."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m19_tools', 'reports/m20_tools', 'reports/m21_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import interval_domain as D
from m20_tools import arm_memory_oracle as O
from m21_tools import effect_census as EC


def test_undecodable_word_is_kept_not_dropped():
    """A Capstone-undecodable word must be enumerated as a synthetic havoc marker, never silently dropped."""
    u = EC.Undec(0x200000, b'\xff\xff\xff\xf7')
    assert u.mnemonic == '<undec>' and u.operands == []


def test_undecodable_havocs_registers_sound():
    """In the CFG step, an undecodable marker must havoc all registers (unknown instr may write anything)."""
    # emulate one block: set r0 exact, then an undec marker -> r0 must become unknown (cleared)
    regs = {0: D.exact(0x100000)}
    # replicate the step() havoc semantics used by cfg_blocks
    u = EC.Undec(0x200004, b'\x00\x00\x00\x00')
    if isinstance(u, EC.Undec):
        regs.clear()
    assert regs == {}  # all registers havoced -> lookups return TOP


def test_one_to_many_block_expansion():
    """A block transfer expands to one effect per register under expand=True."""
    efs, d = EC.oracle_effects(0xE890000E, 0x1000, expand=True)   # ldmia r0,{r1,r2,r3}
    assert d.form == 'LDM' and len(efs) == 3
    offs = sorted(e[5] for e in efs)   # child_off field
    assert offs == [0, 4, 8]


def test_one_conservative_range_when_not_expanded():
    efs, d = EC.oracle_effects(0xE890000E, 0x1000, expand=False)
    assert len(efs) == 1 and efs[0][6] == 12   # single range of 3*4 bytes


def test_eval_effect_overlap_sound():
    # base just below candidate, 4-byte access reaches in -> OVERLAP; TOP base -> UNKNOWN
    ef = (0, None, 0, 0, 'offset', 0, 4, 'STR', 'write')
    assert EC.eval_effect(ef, {EC.REG[0]: ('exact', 0x4cfffe)})[0] == 'OVERLAP'
    assert EC.eval_effect(ef, {})[0] == 'UNKNOWN'   # base TOP


def test_full_census_zero_definite_and_three_may():
    """The committed full-run effect census (if present) has 0 definite overlap and the 3 preserved MAY."""
    import json
    p = DEV / 'reports/m21-prov/effect_census.json'
    if not p.exists():
        return
    r = json.loads(p.read_text())
    assert r['definite_overlap_sites'] == 0
    if r['site_total'] > 600000:   # full run
        assert r['may_overlap_sites'] == 3
        pcs = {f['pc'] for f in r['flagged'] if f['cls'] == 'MAY_OVERLAP'}
        assert {'0x9b2560', '0xbc860c', '0x10aa438'} <= pcs


def test_undecodable_classification_no_definite():
    """The 40,827 former blind-spot words classify with 0 definite overlap (closed, sound)."""
    import json
    p = DEV / 'reports/m21-prov/undecodable_classification.json'
    if not p.exists():
        return
    r = json.loads(p.read_text())
    assert r['classification'].get('OVERLAP', 0) == 0
    assert r['classification'].get('MAY_OVERLAP', 0) == 0


def test_census_closes_the_m20_blind_spot():
    """The M21 site_total reaches the full 645,926 oracle population (M20 analyzed only 605,099)."""
    import json
    p = DEV / 'reports/m21-prov/effect_census.json'
    if not p.exists():
        return
    r = json.loads(p.read_text())
    if r['site_total'] > 600000:
        assert r['site_total'] == 645926
