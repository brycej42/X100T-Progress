# SPDX-License-Identifier: GPL-2.0-or-later
"""M28: tracker update from the M27 tracker (unchanged). 0 status changes. hide-films stays NOT_IMPLEMENTED: M28
implements and tests only its card-film part (IDs 200-215); FujiMod's hide-films also hides built-in films, has a
default hidden set and an on-camera HIDE FILMS page. Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

SRC = Path('reports/m27-prov/fujimod_tracker_m27.json')
OUT = Path('reports/m28-prov/fujimod_tracker_m28.json')
NOTES = {
    'hide-films': 'M28 PARTIAL (emulator only): card films 200-215 hidden by SETTINGS.JSN {"films": {"hidden": [...]}} '
                  '(FujiMod format); hidden films still load and stay recallable; the selected film keeps its row; '
                  'tests/test_m28_hide_films.py. Missing for the full feature: built-in films 0-23, the default '
                  'hidden set, the HIDE FILMS page. Status unchanged.',
    'controls': 'M28: firmware descriptor 0xb66be4 (GPIO 3.8/3.9, transition table 0xb66c3c, guard 0x945d20) located '
                'and equal to upstream fujimod#378 data; emulator: one modeled detent = two Q rows. Physical rotation '
                'sense unresolved. NOT_IMPLEMENTED.',
}


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    out = copy.deepcopy(json.loads(SRC.read_text()))
    out.update(schema='m28-fujimod-tracker-1', generated='2026-11-18', derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            if r['original_text'] == 'hide-films':
                r['emulator_tests'] = sorted(set(r['emulator_tests']) | {'test_m28_hide_films'})
            r['last_verified'] = '2026-11-18'
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    out['counts_m28'] = dict(records=len(out['records']), current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m28_changes'], out['m28_status_changes'] = changes, 0
    out['roadmap_m28'] = [dict(item='hide-films: built-in films, default set, HIDE FILMS page', priority=1),
                          dict(item='AAPCS: close the 51 failing callees (indirect calls, svc) or bound them', priority=2),
                          dict(item='DMA destinations at run time (NAND table rows, SD, memory DMA)', priority=3),
                          dict(item='command dial: detent calibration and physical sense (needs evidence)', priority=4)]
    OUT.write_text(json.dumps(out, indent=1))
    print(out['counts_m28'], len(changes))


if __name__ == '__main__':
    build()
