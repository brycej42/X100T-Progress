# SPDX-License-Identifier: GPL-2.0-or-later
"""M64: the authoritative FujiMod feature inventory, M58's generated inventory (unchanged through M63) with M64's updates
applied (reports/m64_tools/inventory_updates.json). Writes reports/m64-prov/feature_inventory.generated.json (the new
authoritative copy; M58's stays as sealed). The 65 entries and their names are the historical denominator: updates may change an
entry, never add or remove one. Never edit the output by hand.

Usage: python reports/m64_tools/inventory.py"""
import collections
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
BASE = DEV / 'reports/m58-prov/feature_inventory.generated.json'
UPDATES = DEV / 'reports/m64_tools/inventory_updates.json'
OUT = DEV / 'reports/m64-prov/feature_inventory.generated.json'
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
    if len(features) != 65 or [r['name'] for r in features] != [r['name'] for r in base['features']]:
        raise SystemExit('the historical 65 entries changed')
    counts = collections.Counter(r['status'] for r in features)
    out = dict(schema='x100t-feature-inventory-1', milestone='M64', base=BASE.relative_to(DEV).as_posix(), units=base['units'],
               counts={c: counts.get(c, 0) for c in CLASSES}, total=len(features), features=features)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    print(out['total'], out['counts'])


if __name__ == '__main__':
    main()
