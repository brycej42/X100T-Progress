# SPDX-License-Identifier: GPL-2.0-or-later
"""M77 upstream integration ledger: M76's generated ledger (reports/m76-prov/integration_ledger.json, 78 records) with only
the records M77 affects updated; every other record is carried unchanged. M77's facts are appended to the M76 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M77 inventory
(reports/m77_tools/inventory.py). No upstream source was copied into the mod in M77: naming at creation is our own
text-entry controller and the M50 save route; the upstream review is X100T_M77_UPSTREAM_DELTA_INDEX.md. The only upstream
code used is FujiMod main itself as experimental build 5 (opt-in, X100T_M77_EXPERIMENTAL_EMULATOR.md).
Writes reports/m77-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m77_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m76-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m77-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m77-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M77 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m76_text_entry_and_aspects.py; tests/test_m77_naming_and_builds.py'),
            APPEND=dict(x100t_evidence='M77: NAME RECIPE: NEW RECIPE saves the live settings under a typed name as the next '
                                       'RECnnnnn.JSN; duplicate names refused at creation and rename; cancel writes nothing '
                                       '(X100T_M77_RECIPE_INTEGRATION.md)',
                        remaining_work='M77: C1-C7 names (B-17); -47/-48/-49 not exercised; upstream a private upstream change/#2268/#2902/#3028 '
                                       'reviewed, not copied (X100T_M77_UPSTREAM_DELTA_INDEX.md)')),
        inv('AUTO-UPDATE CURRENT / SAVE ALL / SAVE CURRENT AS NEW'): dict(
            APPEND=dict(x100t_evidence='M77: SAVE CURRENT AS NEW with a name through NAME RECIPE',
                        remaining_work='M77: AUTO-UPDATE CURRENT and SAVE ALL deferred')),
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
        raise SystemExit('ledger records differ from M76')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M77', 'date': '2026-12-11', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M77)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m77_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m77-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
