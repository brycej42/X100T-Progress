# SPDX-License-Identifier: GPL-2.0-or-later
"""M31: tracker update from the M30 tracker (unchanged). 0 status changes: hide-films stays EMULATOR_ONLY,
recipe-exif stays NOT_IMPLEMENTED (host transform only; now idempotent, thumbnail and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m30-prov/fujimod_tracker_m30.json')
OUT = Path('reports/m31-prov/fujimod_tracker_m31.json')
NOTES = {'recipe-exif': 'M31: host transform is idempotent (same recipe = no-op; another recipe refused); IFD1 thumbnail and '
                        'MakerNote verified unchanged (test_m31_gates). Still not in camera. NOT_IMPLEMENTED.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m31-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m31_gates'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m31'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m31_changes'], out['m31_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m31'], changes)


if __name__ == '__main__':
    build()
