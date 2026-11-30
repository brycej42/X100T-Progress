# SPDX-License-Identifier: GPL-2.0-or-later
"""M33: tracker update from the M32 tracker. 0 status changes: hide-films stays EMULATOR_ONLY (picker defect fixed in the emulator mod),
recipe-exif stays NOT_IMPLEMENTED (host transform only; pixels, timestamps and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m32-prov/fujimod_tracker_m32.json')
OUT = Path('reports/m33-prov/fujimod_tracker_m33.json')
NOTES = {'hide-films': 'M33: picker defect FIXED in the emulator mod (fx_film_rows_follow after every recall): a recall into a '
                       'hidden film keeps its row and stock highlights it (runs m33-fix-*); JPEG output byte-identical; '
                       'persists across power-off. Emulator only, not on a camera: EMULATOR_ONLY.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m33-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m33_features', 'test_m33_scenarios'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m33'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m33_changes'], out['m33_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m33'], changes)


if __name__ == '__main__':
    build()
