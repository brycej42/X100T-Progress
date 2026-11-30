# SPDX-License-Identifier: GPL-2.0-or-later
"""M37: tracker update from the M36 tracker. 0 status changes: hide-films stays EMULATOR_ONLY (custom picker OK/Cancel/save/recall/restart verified; slot-list icon defect recorded),
recipe-exif stays NOT_IMPLEMENTED (host transform only; pixels, timestamps and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m36-prov/fujimod_tracker_m36.json')
OUT = Path('reports/m37-prov/fujimod_tracker_m37.json')
NOTES = {'hide-films': 'M37: custom picker on a hidden stored film verified through OK, Cancel, the SAVE CUSTOM SETTING dialog, recall '
                       'and restart, for a built-in (Velvia) and a card film (202); the slot byte never changes unless the dialog '
                       'commits. Display defect (not fixed, needs a decision): the EDIT/SAVE slot list shows a hidden stored film with '
                       'the icon of the first row (PROVIA). EMULATOR_ONLY.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m37-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m37_gates', 'test_m37_scenarios'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m37'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m37_changes'], out['m37_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m37'], changes)


if __name__ == '__main__':
    build()
