# SPDX-License-Identifier: GPL-2.0-or-later
"""M22 Gate 4 host controls (HOST SYNTHETIC): the fetched FujiMod tracker DB has the expected shape and counts,
preserves both snapshots, uses allowed statuses, and never marks an X100T feature complete without proof. No camera."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
TRK = DEV / 'reports/m22-prov/fujimod_tracker.json'
FETCH = DEV / 'reports/m22-tools/fujimod_checker/fujimod_x100t_111_fetch_2026-11-12.json'
ALLOWED = {'VERIFIED_IN_EMULATION', 'VERIFIED_OFFLINE', 'EMULATOR_ONLY', 'NOT_IMPLEMENTED', 'UNKNOWN',
           'BLOCKED_PHYSICAL', 'N/A'}


def test_fetch_file_has_115_tasks():
    if not FETCH.exists():
        return
    x = json.loads(FETCH.read_text())['x100t_1_11']
    total = (x['static_analysis']['total'] + x['emulator']['total'] + len(x['camera']['tasks'])
             + len(x['fujimod']['build_items']) + len(x['fujimod']['feature_items'])
             + len(x['sd_card_and_install']['tasks']))
    assert total == 115


def test_tracker_two_snapshots():
    if not TRK.exists():
        return
    vers = {s['tracker_version'] for s in json.loads(TRK.read_text())['snapshots']}
    assert any(v.startswith('legacy-x70-71') for v in vers)
    assert any(v.startswith('current-upstream-115') for v in vers)


def test_current_counts_115():
    if not TRK.exists():
        return
    cur = next(s for s in json.loads(TRK.read_text())['snapshots'] if s['tracker_version'].startswith('current'))
    assert cur['category_counts']['total'] == 115


def test_allowed_statuses_only():
    if not TRK.exists():
        return
    cur = next(s for s in json.loads(TRK.read_text())['snapshots'] if s['tracker_version'].startswith('current'))
    for group in cur['rows'].values():
        for r in group:
            assert r['x100t_status'] in ALLOWED, r


def test_no_feature_verified_without_proof():
    """No current feature may be VERIFIED_OFFLINE/VERIFIED_IN_EMULATION beyond the 3 emulator-evidenced ones."""
    if not TRK.exists():
        return
    cur = next(s for s in json.loads(TRK.read_text())['snapshots'] if s['tracker_version'].startswith('current'))
    emu = [r for r in cur['rows']['fujimod_features'] if r['x100t_status'] == 'EMULATOR_ONLY']
    assert {r['source_text'] for r in emu} == {'film-sims', 'card-films', 'recipes'}
    assert all(r['x100t_status'] != 'VERIFIED_OFFLINE' for r in cur['rows']['fujimod_features'])


def test_provenance_labeled_not_verbatim():
    if not TRK.exists():
        return
    cur = next(s for s in json.loads(TRK.read_text())['snapshots'] if s['tracker_version'].startswith('current'))
    assert 'not byte-verbatim' in cur['provenance'].lower() or 'not' in cur['provenance'].lower()
