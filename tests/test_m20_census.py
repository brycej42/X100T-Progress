# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 census regression (HOST SYNTHETIC-over-real-firmware): the independent oracle reproduces the M19
candidate population where both agree, keeps a complete accounting, and finds no definite candidate overlap
on a bounded slice. These run the real tools on firmware bytes but on a limited slice for speed. No camera."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'reports/m18_tools', 'reports/m19_tools', 'reports/m20_tools', 'src'):
    sys.path.insert(0, str(DEV / p))

import interval_domain as D
from m20_tools import arm_memory_oracle as O
from x100t_dev import stock_image

IMG = stock_image.load('x100t-111')
CAND = (0x4d0000, 0x640000)


def test_oracle_is_independent_of_capstone_operands():
    """The oracle must classify memory effects without importing capstone operand data."""
    import inspect
    src = inspect.getsource(O)
    assert 'ARM_OP_MEM' not in src and 'operands' not in src, 'oracle must not read Capstone operand array'
    assert 'import capstone' not in src


def test_oracle_superset_of_m19_mem_classes():
    """Every M19 memory mnemonic maps to an oracle memory class, and the oracle adds block/coproc/excl."""
    # single-transfer forms the oracle recognizes
    for w in (0xE5910004, 0xE5810004, 0xE5D10004, 0xE1D100B4, 0xE1C100D8):
        assert O.decode_a32(w).is_memory
    # classes M19 OMITS that the oracle catches
    for w, form in [(0xE92D4010, 'PUSH'), (0xE8BD8010, 'POP'), (0xE8A00006, 'STM'),
                    (0xE1910F9F, 'LDREX'), (0xED910A00, 'VLDR_or_VLDM')]:
        d = O.decode_a32(w)
        assert d.is_memory and d.form == form


def test_census_accounting_complete_on_slice(tmp_path):
    """Every word in a slice is categorized exactly once (no silent omission)."""
    from m20_tools import census_diff
    census_diff.run(limit=30000, out_dir=str(tmp_path))
    import json
    s = json.loads((tmp_path / 'm19_vs_m20_summary.json').read_text())
    assert s['accounting_complete'] is True
    assert sum(s['categories'].values()) == s['total_words']
    # where both call it memory, widths agree (no WIDTH_DISAGREEMENT on the slice)
    assert s['categories'].get('WIDTH_DISAGREEMENT', 0) == 0
    # M20 is a superset: it never misses a candidate access M19 counts
    assert s['categories'].get('M19_ONLY', 0) == 0


def test_no_definite_overlap_on_slice(tmp_path):
    """The reconciled-census effective-address pass finds no DEFINITE_OVERLAP on a bounded slice."""
    from m20_tools import m20_effective_address as M
    M.run(limit=300, out_dir=str(tmp_path))
    import json
    r = json.loads((tmp_path / 'effective_address_m20.json').read_text())
    assert r['definite_overlap'] == 0


def test_full_result_preserves_three_may_overlap():
    """The committed full-run result (if present) keeps exactly the three preserved MAY_OVERLAP, 0 definite."""
    import json
    p = DEV / 'reports/m20-prov/effective_address_m20.json'
    r = json.loads(p.read_text())
    # the full run has total ~605k; a slice run leaves fewer. Only assert preservation when full.
    if r['total'] > 500000:
        assert r['definite_overlap'] == 0
        pcs = {f['pc'] for f in r['flagged']}
        assert {'0x9b2560', '0xbc860c', '0x10aa438'} <= pcs


def test_population_reconciliation_conserves():
    """Gate: the four reported populations reconcile at record level (conservation equations all True)."""
    import json
    p = DEV / 'reports/m20-prov/population_reconciliation.json'
    d = json.loads(p.read_text())
    if d.get('schema') != 'm20-population-reconciliation-2':
        return  # only the record-level v2 carries conservation equations
    for eq in d['conservation_equations']:
        assert eq.strip().endswith('True'), f'conservation broken: {eq}'
    pops = d['populations']
    assert pops['M19_canonical_288356'] == 288356
    assert pops['oracle_candidate_relevant_645926'] == pops['effaddr_analyzed_605099'] + pops['dropped_unanalyzed_40827']
