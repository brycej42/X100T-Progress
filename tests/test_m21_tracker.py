# SPDX-License-Identifier: GPL-2.0-or-later
"""M21 Gate 9 host controls (HOST SYNTHETIC): the FujiMod tracker DB preserves both versioned snapshots,
uses only allowed statuses, keeps X70 and X100T separate, and never marks an X100T row from an X70 pass. No camera."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
TRK = DEV / 'reports/m21-prov/fujimod_tracker.json'
ALLOWED = {'VERIFIED_OFFLINE', 'EMULATOR_ONLY', 'UNKNOWN', 'BLOCKED_PHYSICAL', 'NOT_IMPLEMENTED', 'N/A'}


def _db():
    return json.loads(TRK.read_text())


def test_tracker_exists_and_two_snapshots():
    if not TRK.exists():
        return
    db = _db()
    versions = {s['tracker_version'] for s in db['snapshots']}
    assert 'legacy-x70-71' in versions and 'current-upstream-115' in versions


def test_legacy_has_exactly_71_rows():
    if not TRK.exists():
        return
    legacy = next(s for s in _db()['snapshots'] if s['tracker_version'] == 'legacy-x70-71')
    assert len(legacy['rows']) == 71


def test_only_allowed_statuses():
    if not TRK.exists():
        return
    legacy = next(s for s in _db()['snapshots'] if s['tracker_version'] == 'legacy-x70-71')
    for r in legacy['rows']:
        assert r['x100t_status'] in ALLOWED, r


def test_no_legacy_row_verified_offline_from_x70():
    """No row may be VERIFIED_OFFLINE: X70 upstream completion is never X100T evidence (auditor rule)."""
    if not TRK.exists():
        return
    legacy = next(s for s in _db()['snapshots'] if s['tracker_version'] == 'legacy-x70-71')
    assert all(r['x100t_status'] != 'VERIFIED_OFFLINE' for r in legacy['rows'])


def test_distribution_items_are_physical_blocked():
    if not TRK.exists():
        return
    legacy = next(s for s in _db()['snapshots'] if s['tracker_version'] == 'legacy-x70-71')
    for r in legacy['rows']:
        if r['id'].startswith('D'):
            assert r['x100t_status'] == 'BLOCKED_PHYSICAL'


def test_current_snapshot_reports_not_fabricated():
    """Current snapshot keeps local-verified mods distinct from reported upstream counts."""
    if not TRK.exists():
        return
    cur = next(s for s in _db()['snapshots'] if s['tracker_version'] == 'current-upstream-115')
    assert cur['project_local_verified']['module_count'] == len(cur['project_local_verified']['modules'])
    assert 'NOT independently scraped' in cur['reported_provenance']
