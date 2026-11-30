# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 5: tracker update. Reads the M25 tracker (unchanged) and writes reports/m26-prov/fujimod_tracker_m26.json
with M26 evidence and feasibility notes. Statuses change only with concrete test evidence; none changes in M26.
Offline only. No camera."""
import copy
import json
from collections import Counter
from pathlib import Path

TODAY = '2026-11-16'
SRC = Path('reports/m25-prov/fujimod_tracker_m25.json')
OUT = Path('reports/m26-prov/fujimod_tracker_m26.json')

EVIDENCE = {
    'recipes': ('M26: editor-written recipe files recalled through C1-C7 in fresh X100T emulator boots reproduce the '
                'stock-setting readback of the hand-written reference runs; with an allowed ISO the editor film and DR '
                'reach stock; DR200/DR400 without a sufficient ISO are refused and rolled back to the stock slot '
                'exactly, per the stock menu rule (tests/test_m26_recipe_recall.py). Emulator only.',
                ['test_m26_recipe_recall', 'test_m25_recipe_editor']),
}
FEASIBILITY = {
    'recipe-exif': 'M26 host prototype Recipe.exif_summary() builds the description string; writing it into the '
                   'JPEG needs the stock EXIF writer path located on X100T 1.11 (not done). NOT_IMPLEMENTED.',
    'hide-films': 'Feasible offline: the emulator mod already adds films to the native picker (film_menu.py); hiding '
                  'means filtering picker rows and the Q-menu list, then emulator tests per surface. NOT_IMPLEMENTED.',
    'menu-order': 'Feasible offline in principle: needs the stock menu table layout (menu_trace.py located rows) and '
                  'a reorder hook; risk to existing menu tests is high. NOT_IMPLEMENTED.',
    'date-folders': 'Needs the stock DCF folder-name routine located on X100T; then a virtual-card emulator test. '
                    'NOT_IMPLEMENTED.',
    'sd-volume-name': 'Needs the stock FORMAT volume-label path; emulator FORMAT already works on a virtual card '
                      '(test_card_and_sweep). NOT_IMPLEMENTED.',
}


def build():
    db = json.loads(SRC.read_text())
    out = copy.deepcopy(db)
    out['schema'] = 'm26-fujimod-tracker-1'
    out['generated'] = TODAY
    out['derived_from'] = str(SRC)
    changes = []
    for r in out['records']:
        if r['category'] != 'fujimod_feature':
            continue
        name = r['original_text']
        if name in EVIDENCE:
            text, tests = EVIDENCE[name]
            r['existing_x100t_evidence'] = (r['existing_x100t_evidence'] + ' | ' if r['existing_x100t_evidence'] else '') + text
            r['emulator_tests'] = sorted(set(r['emulator_tests']) | set(tests))
            r['last_verified'] = TODAY
            changes.append(dict(id=r['stable_id'], change='evidence added', status=r['status']))
        if name in FEASIBILITY:
            r['note'] = (r['note'] + ' | ' if r['note'] else '') + FEASIBILITY[name]
            r['last_verified'] = TODAY
            changes.append(dict(id=r['stable_id'], change='feasibility note', status=r['status']))
    cur = [r for r in out['records'] if r['source_snapshot'] != 'legacy-x70-71']
    leg = [r for r in out['records'] if r['source_snapshot'] == 'legacy-x70-71']
    out['counts_m26'] = dict(legacy_status=dict(Counter(r['status'] for r in leg)),
                             current_status=dict(Counter(r['status'] for r in cur)),
                             current_feature_status=dict(Counter(r['status'] for r in cur if r['category'] == 'fujimod_feature')))
    out['m26_changes'] = changes
    out['m26_status_changes'] = 0
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out['counts_m26'], indent=1))
    print('changes', len(changes))


if __name__ == '__main__':
    build()
