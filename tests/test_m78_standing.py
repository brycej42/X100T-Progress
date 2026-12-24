# SPDX-License-Identifier: GPL-2.0-or-later
"""M78: the standing records keep the historical denominators (65 inventory entries, 78 ledger records), name exactly the
entries M78 updated, add B-20 and leave every class unchanged (X100T_M78_HANDOFF.md)."""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
PROV = DEV / 'reports/m78-prov'


def test_inventory_keeps_65_with_no_class_change():
    inventory = json.loads((PROV / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert inventory['milestone'] == 'M78' and inventory['total'] == 65 and inventory['changes'] == []
    assert len(inventory['updated']) == 8 and 'GRAIN TEXTURE' in inventory['updated']


def test_ledger_keeps_78_records():
    ledger = json.loads((PROV / 'integration_ledger.json').read_text(encoding='utf-8'))
    assert ledger['milestone'] == 'M78' and len(ledger['records']) == 78
    assert ledger['changed'] == ['INV-01', 'INV-20', 'INV-23', 'INV-24', 'INV-50', 'INV-57', 'M61-A-02', 'M61-A-03',
                                 'M61-D-01', 'M61-D-03']


def test_blockers_add_b20_and_remove_none():
    blockers = json.loads((DEV / 'X100T_BLOCKER_DATABASE.json').read_text(encoding='utf-8'))['blockers']
    # M80 correction (2026-12-15): the standing database is M80's, which appends B-21 (crop RESIZE stall), B-22 (build 9
    # screenshot hang) and B-23 (no virtual PC in our runner) after B-20 (X100T_M80_HANDOFF.md); B-01..B-20 keep their
    # order and none is removed, so the M78 check is made on that prefix and on B-20 by id
    # M81 correction (2026-12-16): the standing database is M81's, which appends B-24 (smartphone P2P device mode) and
    # B-25 (emulator RAW CONVERSION ignores RAFData crops) after B-23 and resolves or corrects B-21..B-23 in place
    # (X100T_M81_HANDOFF.md); none is removed, so the M80 check is kept on the B-01..B-23 prefix
    # M82 correction (2026-12-16): the standing database is M82's, which resolves B-25 in place (reclassified: stock
    # behavior) and appends B-26 (a partial VIGNETTE recipe not listed natively) (X100T_M82_HANDOFF.md); none is removed,
    # so the M81 check is kept on the B-01..B-25 prefix
    ids = [b['id'] for b in blockers]
    assert ids[:20] == ['B-%02d' % i for i in range(1, 21)] and ids[20:23] == ['B-21', 'B-22', 'B-23']
    # M85 correction (2026-12-19): the standing database is M85's, which appends B-27 and B-28 after B-26 and removes
    # none (X100T_M85_BLOCKERS.md), so the M82 check is kept on B-26 by position and the appended pair is named
    # M86 correction (2026-12-22): M86 appends B-29 and removes none
    # M87 correction (2026-12-23): M87 appends B-30 and B-31 and removes none
    assert ids[23:25] == ['B-24', 'B-25'] and ids[25:26] == ['B-26'] and ids[26:] == ['B-27', 'B-28', 'B-29', 'B-30', 'B-31']
    # M79 correction (2026-12-15): the standing database is M79's, where B-20 is closed as stock AUTO POWER OFF
    # (X100T_M79_B20_POWER_STATE.md); M78 opened it, and the set of blockers is unchanged
    assert blockers[19]['status'].startswith('CLOSED (not a defect: stock AUTO POWER OFF')


def test_candidate_builds_are_identified_and_opt_in():
    loader = (DEV / 'experimental/m63_loader/loader.py').read_text()
    for build, sha in (('6', '3f525c0726551ceff4c56500d67f2fb6df485e0487ec5a5240a65dea82f462f6'),
                       ('7', 'ca2cc4d0c0a47bb1b8cda5752f2925773f2313dc98a95d956b5ffb6d83103566'),
                       ('8', '859c092392272650fd397989ea01d04a5b23fc8cc17f2db643a6e301834fe78b')):
        assert f"'{build}': ('m78/pkg{build}', '{sha}')" in loader
        assert sha in (PROV / f'experimental/pkg{build}.sha256').read_text()
    assert "DEFAULT_BUILD = '4'" in loader
