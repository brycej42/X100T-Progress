# SPDX-License-Identifier: GPL-2.0-or-later
"""M35: tracker update from the M34 tracker. 0 status changes: hide-films stays EMULATOR_ONLY (direct-pick rows fixed),
recipe-exif stays NOT_IMPLEMENTED (host transform only; pixels, timestamps and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m34-prov/fujimod_tracker_m34.json')
OUT = Path('reports/m35-prov/fujimod_tracker_m35.json')
NOTES = {'hide-films': 'M35: rows also follow every menu/popup close (x100t_fx_context), so a hidden film leaves the pickers as '
                       'soon as the camera leaves it (runs m35-fix-*: shooting-menu picker and Q). Fn and custom pickers not driven. '
                       'EMULATOR_ONLY.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m35-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m35_gates', 'test_m35_scenarios'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m35'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m35_changes'], out['m35_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m35'], changes)


if __name__ == '__main__':
    build()
