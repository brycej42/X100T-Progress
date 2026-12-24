# SPDX-License-Identifier: GPL-2.0-or-later
"""M83: the authoritative FujiMod feature inventory, M82's generated inventory with M83's updates applied
(reports/m83_tools/inventory_updates.json). Writes reports/m83-prov/feature_inventory.generated.json (the new
authoritative copy; M82's stays as sealed). The 65 entries and their names are the historical denominator: updates may
change an entry, never add or remove one. An update's `limitations_m83` is appended to the entry's limitations (the earlier
text is kept); any other key replaces that field. Never edit the output by hand.

Usage: python reports/m83_tools/inventory.py"""
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV  # noqa: E402  (installs the write guard)
BASE = DEV / 'reports/m82-prov/feature_inventory.generated.json'
UPDATES = DEV / 'reports/m83_tools/inventory_updates.json'
OUT = DEV / 'reports/m83-prov/feature_inventory.generated.json'
CLASSES = ('NOT IMPLEMENTED', 'BLOCKED', 'HOST ONLY', 'EMULATOR PARTIAL', 'EMULATOR VERIFIED', 'HARDWARE VERIFIED', 'HARDWARE LIMITATION')


def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    updates = json.loads(UPDATES.read_text(encoding='utf-8'))
    rows = {r['name']: dict(r) for r in base['features']}
    for name, update in updates['features'].items():
        if name not in rows:
            raise SystemExit('update for an unknown feature: ' + name)
        update = dict(update)
        extra = update.pop('limitations_m83', None)
        rows[name].update(update)
        if extra:
            before = rows[name].get('limitations')
            rows[name]['limitations'] = (before + ' ' if before else '') + 'M83: ' + extra
    for r in rows.values():
        if r['status'] not in CLASSES:
            raise SystemExit('bad class %r for %s' % (r['status'], r['name']))
    features = list(rows.values())
    if len(features) != 65 or [r['name'] for r in features] != [r['name'] for r in base['features']]:
        raise SystemExit('the historical 65 entries changed')
    counts = collections.Counter(r['status'] for r in features)
    before = base['counts']
    changes = [dict(name=n, before=r['status'], after=rows[n]['status']) for n, r in
               ((r['name'], r) for r in base['features']) if r['status'] != rows[n]['status']]
    out = dict(schema='x100t-feature-inventory-1', milestone='M83', base=BASE.relative_to(DEV).as_posix(), units=base['units'],
               counts={c: counts.get(c, 0) for c in CLASSES}, total=len(features), changes=changes,
               updated=sorted(updates['features']), features=features)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    print(out['total'], out['counts'], 'from', {c: before.get(c, 0) for c in CLASSES}, changes)


if __name__ == '__main__':
    main()
