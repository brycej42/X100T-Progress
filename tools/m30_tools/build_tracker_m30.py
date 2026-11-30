# SPDX-License-Identifier: GPL-2.0-or-later
"""M30: tracker update from the M29 tracker (unchanged). 0 status changes.
recipe-exif stays NOT_IMPLEMENTED: FujiMod writes the tag in camera; M30 adds a host-side SD transform
(src/x100t_dev/recipe_exif.py) tested on emulator JPEGs, which is not the camera feature. hide-films (EMULATOR_ONLY since
M29) gains the host HIDE FILMS page model and end-to-end page tests. Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m29-prov/fujimod_tracker_m29.json')
OUT = Path('reports/m30-prov/fujimod_tracker_m30.json')
NOTES = {
    'recipe-exif': ('M30: host-side SD transform writes the recipe into EXIF ImageDescription of an emulator JPEG (in-place '
                    'IFD0 insert, content tags and pixels unchanged; refuses when the 64 KiB Exif segment would overflow); '
                    'tests test_m30_gates, test_m30_features. Not in camera. NOT_IMPLEMENTED.', ['test_m30_gates', 'test_m30_features']),
    'hide-films': ('M30: host HIDE FILMS page model (src/x100t_dev/hide_films_page.py) edits films.hidden; a page-written card '
                   'hides rows in the emulator and unhiding restores them (test_m30_features). Still no on-camera page.',
                   ['test_m30_gates', 'test_m30_features']),
}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m30-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            text, tests = NOTES[r['original_text']]
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + text
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | set(tests))
            r['last_verified'] = '2026-11-19'
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m30'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m30_changes'], out['m30_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m30'], changes)


if __name__ == '__main__':
    build()
