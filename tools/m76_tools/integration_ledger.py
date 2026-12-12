# SPDX-License-Identifier: GPL-2.0-or-later
"""M76 upstream integration ledger: M75's generated ledger (reports/m75-prov/integration_ledger.json, 78 records) with only
the records M76 affects updated; every other record is carried unchanged. M76's facts are appended to the M75 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M76 inventory
(reports/m76_tools/inventory.py). No upstream source was copied in M76: the text-entry page is our own controller on
stock menu resources, the rename uses the M64 UPDATE transaction, and the added ratios use M75's crop path.
Writes reports/m76-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m76_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m75-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m76-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m76-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M76 final)'
M76_TESTS = 'tests/test_m75_shape_and_aspect.py; tests/test_m76_text_entry_and_aspects.py'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            SET=dict(existing_tests=TESTS + '; ' + M76_TESTS),
            APPEND=dict(x100t_evidence='M76: 17:6, 2.35:1 and 7:6 added at L, M and S (27 choices); exactly centered crops '
                                       'located in stock 3:2 references; Q cycles all 27 and shows the active added ratio '
                                       '(X100T_M76_Q_ASPECT.md, X100T_M76_ADDITIONAL_ASPECTS.md)',
                        remaining_work='M76: custom ratios and hide; B-15 and B-16 carried; camera evidence (B-01)')),
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m73_tone_keys_and_recipe_cursor.py; tests/test_m74_persistence_and_brackets.py; '
                                    'tests/test_m74_raf_dissect.py; tests/test_m76_text_entry_and_aspects.py'),
            APPEND=dict(x100t_evidence='M76: RENAME RECIPE through a native text-entry page and the M64 UPDATE transaction; '
                                       'only the name bytes change (X100T_M76_RECIPE_NAMING.md)',
                        remaining_work='M76: naming at SAVE CURRENT SETTINGS; C1-C7 names (B-17); -47/-48/-49 not exercised')),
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
        raise SystemExit('ledger records differ from M75')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M76', 'date': '2026-12-11', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M76)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m76_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m76-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
