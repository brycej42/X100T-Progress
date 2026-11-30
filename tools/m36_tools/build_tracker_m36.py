# SPDX-License-Identifier: GPL-2.0-or-later
"""M36: tracker update from the M35 tracker. 0 status changes: hide-films stays EMULATOR_ONLY (Fn and custom pickers exercised; edited-slot rows fixed),
recipe-exif stays NOT_IMPLEMENTED (host transform only; pixels, timestamps and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m35-prov/fujimod_tracker_m35.json')
OUT = Path('reports/m36-prov/fujimod_tracker_m36.json')
NOTES = {'hide-films': 'M36: all four pickers driven (shooting menu, Q, Fn via Fn1 = FILM SIMULATION, custom via C1 edit). Fixed: '
                       'a hidden film stored in the C1-C7 slot being edited now keeps its row in the custom picker (it opened on '
                       'PROVIA before). EMULATOR_ONLY.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m36-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m36_gates', 'test_m36_scenarios'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m36'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m36_changes'], out['m36_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m36'], changes)


if __name__ == '__main__':
    build()
