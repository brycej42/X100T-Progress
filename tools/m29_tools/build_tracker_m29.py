# SPDX-License-Identifier: GPL-2.0-or-later
"""M29: tracker update from the M28 tracker (unchanged). ONE status change, with test evidence:
hide-films NOT_IMPLEMENTED -> EMULATOR_ONLY. Scope: SETTINGS.JSN {"films": {"hidden": [...]}} hides built-in (0-23) and
card (200-215) films from every picker in the X100T emulator, keeps the selected film's row, never empties a picker,
and leaves recipes and JPEG output unchanged (tests/test_m28_hide_films.py, tests/test_m29_hide_builtin.py).
Not included: the on-camera HIDE FILMS page and FujiMod's default hidden set (none by choice). No physical claim.
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m28-prov/fujimod_tracker_m28.json')
OUT = Path('reports/m29-prov/fujimod_tracker_m29.json')
EVIDENCE = ('M29: built-in films 0-23 and card films 200-215 hidden by SETTINGS.JSN films.hidden in the X100T emulator; '
            'selected film kept; recipes and JPEG output unchanged (test_m28_hide_films, test_m29_hide_builtin). '
            'No on-camera HIDE FILMS page; no default hidden set. Emulator only.')
NOTES = {'controls': 'M29: dial decoder emits one event per half quadrature cycle (firmware table 0xb66c3c); the emulator '
                     'encoder schedules full cycles per modeled detent (two events). Calibration needs native support and '
                     'physical evidence (OFFLINE-REQUIRED). NOT_IMPLEMENTED.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m29-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] != 'fujimod_feature':
            continue
        if r['original_text'] == 'hide-films':
            old = r['status']
            r['status'] = 'EMULATOR_ONLY'
            r['status_change'] = dict(from_=old, to='EMULATOR_ONLY', milestone='M29', tests=['test_m28_hide_films', 'test_m29_hide_builtin'])
            r['existing_x100t_evidence'] = EVIDENCE
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m28_hide_films', 'test_m29_hide_builtin'})
            r['last_verified'] = '2026-11-19'
            changes.append(dict(id=r['stable_id'], change='status', **{'from': old, 'to': 'EMULATOR_ONLY'}))
        elif r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    leg = [r for r in out['records'] if r['source_snapshot'] == 'legacy-x70-71']
    out['counts_m29'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')),
                             legacy_feature_status=dict(Counter(r['status'] for r in leg if r['category'] == 'fujimod_feature')))
    out['m29_changes'] = changes
    out['m29_status_changes'] = sum(1 for c in changes if c['change'] == 'status')
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out['counts_m29']), changes)


if __name__ == '__main__':
    build()
