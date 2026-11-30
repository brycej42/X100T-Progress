# SPDX-License-Identifier: GPL-2.0-or-later
"""M47: the authoritative FujiMod feature inventory, M46's generated inventory with M47's updates applied
(reports/m47_tools/inventory_updates.json). Writes reports/m47-prov/feature_inventory.generated.json (the new authoritative
copy; M46's stays as sealed). Never edit the output by hand.

Usage: python reports/m47_tools/inventory.py"""
import collections
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
BASE = DEV / 'reports/m46-prov/feature_inventory.generated.json'
UPDATES = DEV / 'reports/m47_tools/inventory_updates.json'
OUT = DEV / 'reports/m47-prov/feature_inventory.generated.json'
CLASSES = ('NOT IMPLEMENTED', 'BLOCKED', 'HOST ONLY', 'EMULATOR PARTIAL', 'EMULATOR VERIFIED', 'HARDWARE VERIFIED', 'HARDWARE LIMITATION')


def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    updates = json.loads(UPDATES.read_text(encoding='utf-8'))
    rows = {r['name']: dict(r) for r in base['features']}
    for name, update in updates['features'].items():
        if name not in rows:
            raise SystemExit('update for an unknown feature: ' + name)
        rows[name].update(update)
    for r in rows.values():
        if r['status'] not in CLASSES:
            raise SystemExit('bad class %r for %s' % (r['status'], r['name']))
    features = list(rows.values())
    counts = collections.Counter(r['status'] for r in features)
    out = dict(schema='x100t-feature-inventory-1', milestone='M47', base=BASE.relative_to(DEV).as_posix(), units=base['units'],
               counts={c: counts.get(c, 0) for c in CLASSES}, total=len(features), features=features)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    print(out['total'], out['counts'])


if __name__ == '__main__':
    main()
