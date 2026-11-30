# SPDX-License-Identifier: GPL-2.0-or-later
"""M32: tracker update from the M31 tracker. 0 status changes: hide-films stays EMULATOR_ONLY (picker defect noted),
recipe-exif stays NOT_IMPLEMENTED (host transform only; pixels, timestamps and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m31-prov/fujimod_tracker_m31.json')
OUT = Path('reports/m32-prov/fujimod_tracker_m32.json')
NOTES = {'recipe-exif': 'M32: decoded pixels identical with and without the tag; only IFD0 ImageDescription added; timestamps, '
                        'MakerNote and IFD1 unchanged; 54 characters fit, 55 refused (test_m32_features). Host only. NOT_IMPLEMENTED.',
         'hide-films': 'M32 DEFECT (emulator mod, not fixed): picker rows publish when SETTINGS.JSN loads; a recipe that then selects '
                       'a hidden film leaves the current film without a row (run m32-page-hidden-c5-full). Hidden film output is '
                       'unchanged (identical JPEG). Status unchanged: EMULATOR_ONLY.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m32-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m32_features', 'test_m32_scenarios'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m32'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m32_changes'], out['m32_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m32'], changes)


if __name__ == '__main__':
    build()
