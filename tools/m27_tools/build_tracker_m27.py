# SPDX-License-Identifier: GPL-2.0-or-later
"""M27 Gate 9: tracker reconciliation with the new upstream X100T work. Reads the M26 tracker (unchanged) and writes
reports/m27-prov/fujimod_tracker_m27.json. 0 status changes: an upstream PR is not a local feature, and no M27 test
establishes a feature status. Upstream opportunities go into a separate `roadmap_m27` list; no record is added or
removed (186 records: legacy 71 = 28 features + 43 checkpoints, current 115 = 56 features + 59 checkpoints).
Refuses to overwrite. Offline. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

TODAY = '2026-11-18'
SRC = Path('reports/m26-prov/fujimod_tracker_m26.json')
OUT = Path('reports/m27-prov/fujimod_tracker_m27.json')

NOTES = {
    'film-editor': 'M27: one prerequisite of the on-camera editor is now verified: the X100T menu node and cursor ABI '
                   '(src/x100t_dev/menu_abi.py, tests/test_m27_menu_abi.py; agrees with upstream draft a private upstream change). '
                   'Still blocked on the lib/menu port and a verified code region. NOT_IMPLEMENTED.',
    'menu-order': 'M27: feasibility improved: node size, children offset, roots table and cursor layout are verified '
                  'statically and at run time. A reorder hook and its menu tests remain. NOT_IMPLEMENTED.',
    'controls': 'M27: upstream fujimod#378 (open) declares the full X100T control map; its command-dial rotation uses '
                'the same connection as our provisional dial (controls-encoder-3-8-3-9). Direction not located by us. '
                'NOT_IMPLEMENTED.',
    'software-nd': 'M27: distinct from the X100T built-in ND filter that upstream fujimod#379 / a private upstream change model on the '
                   'emulator board; software-nd is a FujiMod exposure feature. NOT_IMPLEMENTED.',
    'color-chrome': 'M27: STATUS REVIEW CANDIDATE. Our emulator runs Color Chrome / FX Blue as emulated ARM equal to the '
                    'reference (X100T_JPEG_SEAM.md). Status unchanged until a per-feature acceptance test is specified.',
    'film-grain': 'M27: STATUS REVIEW CANDIDATE. Our emulator runs grain as emulated ARM equal to the oracle '
                  '(X100T_GRAIN_ARM.md). Status unchanged until a per-feature acceptance test is specified.',
    'halation': 'M27: STATUS REVIEW CANDIDATE. Our emulator runs halation (incl. RED) equal to the oracle '
                '(X100T_RED_HALATION.md). Status unchanged until a per-feature acceptance test is specified.',
}
ROADMAP = [
    dict(item='EVF / LCD presentation and eye sensor', source='fujimod#379, a private upstream change (open)', ours='none',
         action='adapt after merge; display switch heuristic is under upstream review', priority=4),
    dict(item='Built-in ND filter (lens coil register)', source='fujimod#379, a private upstream change (open)', ours='none',
         action='adapt after merge; no recipe interaction', priority=5),
    dict(item='Camera controls (dial, rings, EC/aperture, focus selector, VIEW, Wi-Fi)', source='fujimod#378 (open)',
         ours='keys, menus, Fn; provisional dial', action='locate dial direction statically; then use upstream IDs as test data',
         priority=2),
    dict(item='Recipe EXIF', source='local', ours='host string prototype', action='locate EXIF writer', priority=3),
    dict(item='Hide film simulations', source='local', ours='picker extension exists', action='filter picker and Q rows; '
         'menu ABI now verified', priority=1),
    dict(item='Menu ordering', source='local + a private upstream change', ours='menu ABI verified', action='feasibility study', priority=6),
    dict(item='Date folders', source='local', ours='none', action='locate DCF folder routine', priority=7),
    dict(item='Host Film Editor functions', source='local', ours='recipe editor + warnings', action='extend editor with '
         'card-film (FILMS/*.JSN) editing, tested against the real parser', priority=3),
    dict(item='SD boot / firmware-update emulation', source='a private upstream change (open)', ours='none',
         action='study only; never build media or DAT images here', priority=9),
]


def build():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    db = json.loads(SRC.read_text())
    out = copy.deepcopy(db)
    out.update(schema='m27-fujimod-tracker-1', generated=TODAY, derived_from=str(SRC))
    changes = []
    for r in out['records']:
        if r['category'] == 'fujimod_feature' and r['original_text'] in NOTES:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + NOTES[r['original_text']]
            r['last_verified'] = TODAY
            changes.append(dict(id=r['stable_id'], change='note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    leg = [r for r in out['records'] if r['source_snapshot'] == 'legacy-x70-71']
    out['counts_m27'] = dict(records=len(out['records']), legacy=len(leg), current=len(cur),
                             legacy_features=sum(r['category'] == 'fujimod_feature' for r in leg),
                             current_features=sum(r['category'] == 'fujimod_feature' for r in cur),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m27_changes'] = changes
    out['m27_status_changes'] = 0
    out['roadmap_m27'] = sorted(ROADMAP, key=lambda x: x['priority'])
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out['counts_m27']), 'notes', len(changes))


if __name__ == '__main__':
    build()
