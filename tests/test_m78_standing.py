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
    assert [b['id'] for b in blockers] == ['B-%02d' % i for i in range(1, 21)]
    assert blockers[-1]['status'].startswith('OPEN')


def test_candidate_builds_are_identified_and_opt_in():
    loader = (DEV / 'experimental/m63_loader/loader.py').read_text()
    for build, sha in (('6', '3f525c0726551ceff4c56500d67f2fb6df485e0487ec5a5240a65dea82f462f6'),
                       ('7', 'ca2cc4d0c0a47bb1b8cda5752f2925773f2313dc98a95d956b5ffb6d83103566'),
                       ('8', '859c092392272650fd397989ea01d04a5b23fc8cc17f2db643a6e301834fe78b')):
        assert f"'{build}': ('m78/pkg{build}', '{sha}')" in loader
        assert sha in (PROV / f'experimental/pkg{build}.sha256').read_text()
    assert "DEFAULT_BUILD = '4'" in loader
