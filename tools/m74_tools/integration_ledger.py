# SPDX-License-Identifier: GPL-2.0-or-later
"""M74 upstream integration ledger: M73's generated ledger (reports/m73-prov/integration_ledger.json, 78 records) with only
the records M74 affects updated; every other record is carried unchanged. M74's facts are appended to the M73 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M74 inventory
(reports/m74_tools/inventory.py). No upstream source was copied in M74: film bracketing is stock's own path with the
existing film-menu adapter; the emulator's face-result model and Taylor Chapman's burst rule were read only.
Writes reports/m74-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m74_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m73-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m74-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m74-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M74 final)'
M74_TESTS = 'tests/test_m74_persistence_and_brackets.py; tests/test_m74_raf_dissect.py'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('FILM SIMULATION BKT'): dict(
            SET=dict(existing_tests=TESTS + '; ' + M74_TESTS),
            APPEND=dict(x100t_evidence='M74: native DRIVE > FILM SIMULATION BKT on experimental build 4 with the declared '
                                       'empty face results: every one of the 20 plan-f picker films in a bracket, each frame '
                                       'pixel-identical to the single shot of its film, own FilmMode, sequence 1-3, frames '
                                       'distinct; with HIGHLIGHT +1.5 and with Color Chrome; slots and drive mode survive a '
                                       'power cycle (X100T_M74_FILM_BRACKETING.md)',
                        remaining_work='M74: X100T face-detector latency unmeasured (X-E2S value declared); card films not '
                                       'offered in the bracket picker; camera evidence (B-01)')),
        inv('Continuous-burst limitation of still passes'): dict(
            SET=dict(existing_tests=TESTS + '; ' + M74_TESTS),
            APPEND=dict(x100t_evidence='M74: a held CL press with Color Chrome STRONG gave 5 frames equal to the neutral '
                                       'single shot: the burst skip photographed; brackets run the passes per frame; tone '
                                       'holds in CL, CH and brackets (X100T_M74_BURST_EFFECTS.md)')),
        inv('Extended tone and color steps (half-steps; COLOR beyond ±2)'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m72_half_step_tone.py; tests/test_m73_tone_keys_and_recipe_cursor.py; ' + M74_TESTS),
            APPEND=dict(x100t_evidence='M74: half steps survive stock power-off and a cold power-on (photographs equal '
                                       'uncycled twins); a native step after the restore wins; C2 saves and recalls +1.5 '
                                       'across a cycle; the M73 plan-c RAW difference was focus timing, not tone '
                                       '(X100T_M74_TONE_PERSISTENCE.md, X100T_M74_RAW_INTEGRITY.md)')),
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m73_tone_keys_and_recipe_cursor.py; ' + M74_TESTS),
            APPEND=dict(x100t_evidence='M74: SHOOTING MENU 3 EDIT/SAVE and SELECT CUSTOM SETTING with a half step: CUSTOM 2 '
                                       'page shows HIGHLIGHT TONE +1.5; recall photographed; never-saved CUSTOM 7 recalls 0 '
                                       '(X100T_M74_TONE_PERSISTENCE.md)')),
    }

def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    inventory = {i + 1: r for i, r in enumerate(json.loads(INVENTORY.read_text(encoding='utf-8'))['features'])}
    todo = updates()
    rows, changed = [], []
    for r in base['records']:
        r = dict(r)
        if r['id'] in todo:
            u = todo[r['id']]
            unknown = (set(u.get('SET', {})) | set(u.get('APPEND', {}))) - set(m64.FIELDS)
            if unknown:
                raise SystemExit('unknown fields %s' % sorted(unknown))
            r.update(u.get('SET', {}))
            for field, text in u.get('APPEND', {}).items():
                before = r.get(field) or ''
                r[field] = (before + '; ' if before else '') + text
            changed.append(r['id'])
        if r['id'].startswith('INV-'):
            r['local_status'] = inventory[int(r['id'][4:])]['status']
        rows.append(r)
    if sorted(changed) != sorted(todo) or len(rows) != 78:
        raise SystemExit('ledger records differ from M72')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M74', 'date': '2026-12-10', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M74)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m74_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m74-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
