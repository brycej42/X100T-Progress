# SPDX-License-Identifier: GPL-2.0-or-later
"""M34: tracker update from the M33 tracker. 0 status changes: hide-films stays EMULATOR_ONLY (a hidden row lingers after a direct pick),
recipe-exif stays NOT_IMPLEMENTED (host transform only; pixels, timestamps and MakerNote checked).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m33-prov/fujimod_tracker_m33.json')
OUT = Path('reports/m34-prov/fujimod_tracker_m34.json')
NOTES = {'hide-films': 'M34: direct picks verified (cancel keeps the hidden film; picking away and back works; Q shows it). '
                       'Finding, not fixed: after a direct pick away from a hidden film its row stays listed until the next '
                       'recall or load. EMULATOR_ONLY.',
         'recipes': 'M34: the host editor writes card-film recipes (NNN.JSN, the fx_card_id rule of the mod); a card built only with '
                    'host tools and carried through x100t-card-exchange-1 recalls completely in the emulator (m34-exchange-*). '
                    'EMULATOR_ONLY.'}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m34-fujimod-tracker-1', generated='2026-11-19', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m34_features', 'test_m34_scenarios'})
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m34'] = dict(records=len(out['records']),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m34_changes'], out['m34_status_changes'] = changes, 0
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m34'], changes)


if __name__ == '__main__':
    build()
