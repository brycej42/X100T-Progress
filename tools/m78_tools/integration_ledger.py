# SPDX-License-Identifier: GPL-2.0-or-later
"""M78 upstream integration ledger: M77's generated ledger (reports/m77-prov/integration_ledger.json, 78 records) with only
the records M78 affects updated; every other record is carried unchanged. M78's facts are appended to the M77 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M78 inventory
(reports/m78_tools/inventory.py). The one upstream engine copied into the mod in M78 is lib/tone-effects with the private upstream repository
a private upstream change's VIGNETTE (X100T_M78_SOURCE_PROVENANCE.md); VIGNETTE is not an inventory entry, so it appears in the reports, not here.
Writes reports/m78-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m78_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m77-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m78-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m78-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M78 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m77_naming_and_builds.py; tests/test_m78_duplicate_names.py'),
            APPEND=dict(x100t_evidence='M78: a recipe whose name another file also holds may be set to its unchanged name '
                        '(M77 refused -64); changed and new duplicate names still refused (X100T_M78_RECIPE_STORAGE.md)')),
        inv('FILM SIMULATION (refined and added films)'): dict(
            APPEND=dict(x100t_evidence='M78: a private upstream change rows compared with ours: same method family, different numbers '
                        '(X100T_M78_FILM_CALIBRATION.md)')),
        inv('NOISE REDUCTION modes'): dict(
            APPEND=dict(x100t_evidence='M78: a private upstream change X100T NR menu addresses recorded (X100T_M78_NOISE_REDUCTION.md)',
                        remaining_work='M78: B-02 still blocks levels below -2')),
        inv('RAW CONVERSION additions'): dict(
            APPEND=dict(x100t_evidence='M78: RAW CONVERSION greyed on an L 65:24 FINE+RAW frame; 3:2 converts '
                        '(X100T_M78_PLAYBACK_GEOMETRY.md)')),
        inv('GRAIN TEXTURE'): dict(
            APPEND=dict(x100t_evidence='M78: upstream texture is an engine constant; no user option '
                        '(X100T_M78_GRAIN_TEXTURE.md)')),
        inv('CHECK FOR UPDATES (Wi-Fi)'): dict(
            APPEND=dict(x100t_evidence='M78: candidate build 7 (P14) attaches a synthetic phone; stock never hosts '
                        '(X100T_M78_VIRTUAL_PHONE.md)')),
        'M61-A-02': dict(APPEND=dict(x100t_evidence='M78: unchanged-name rule with duplicate names (X100T_M78_RECIPE_STORAGE.md)')),
        'M61-A-03': dict(APPEND=dict(x100t_evidence='M78: NEW RECIPE with a held name still refused -64 (m78-n78-new-dup)')),
        'M61-D-01': dict(APPEND=dict(x100t_evidence='M78: phone attached on build 7 (P14); no beacon; PC AUTO SAVE supply-off '
                                     'reproduced with and without a capability reply (X100T_M78_VIRTUAL_PHONE.md, '
                                     'X100T_M78_PC_AUTO_SAVE.md)',
                                     remaining_work='M78: B-20; overlay defects at fujimod 4ecd0dcc/22341bb0')),
        'M61-D-03': dict(APPEND=dict(x100t_evidence='M78: a private upstream change e0374fc1560b compared only (X100T_M78_FILM_CALIBRATION.md)')),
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
        raise SystemExit('ledger records differ from M77')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M78', 'date': '2026-12-11', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M78)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m78_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m78-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
