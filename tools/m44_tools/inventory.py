# SPDX-License-Identifier: GPL-2.0-or-later
"""M44: the authoritative FujiMod feature inventory for the X100T. Generated from the M40 inventory of the FujiMod 0.2.0
manual (reports/m40-prov/parity/fujimod_020_inventory_m40.generated.json, 56 documented features) plus the hand-authored
M44 updates and FujiMod 0.2.2 additions (reports/m44_tools/inventory_updates.json). Writes
reports/m44-prov/feature_inventory.generated.json and prints the counts. Never edit the output by hand.

Classes: NOT IMPLEMENTED, BLOCKED, HOST ONLY, EMULATOR PARTIAL, EMULATOR VERIFIED, HARDWARE VERIFIED,
HARDWARE LIMITATION. A feature without an M44 update keeps its M40 state, mapped: blocked -> BLOCKED, emulator ->
EMULATOR PARTIAL, host only -> HOST ONLY, otherwise NOT IMPLEMENTED.

Usage: python reports/m44_tools/inventory.py"""
import collections
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
BASE = DEV / 'reports/m40-prov/parity/fujimod_020_inventory_m40.generated.json'
UPDATES = DEV / 'reports/m44_tools/inventory_updates.json'
OUT = DEV / 'reports/m44-prov/feature_inventory.generated.json'
CLASSES = ('NOT IMPLEMENTED', 'BLOCKED', 'HOST ONLY', 'EMULATOR PARTIAL', 'EMULATOR VERIFIED', 'HARDWARE VERIFIED', 'HARDWARE LIMITATION')
FIELDS = ('status', 'parameters', 'x100t_menu', 'implementation', 'permission', 'image_output', 'persistence', 'recipe',
          'limitations', 'evidence')


def m40_class(feature):
    if feature.get('blocked'):
        return 'BLOCKED'
    if feature.get('emulator_implemented'):
        return 'EMULATOR PARTIAL'
    if feature.get('host_implemented'):
        return 'HOST ONLY'
    return 'NOT IMPLEMENTED'


def main():
    base = json.loads(BASE.read_text())
    updates = json.loads(UPDATES.read_text())
    rows = []
    for feature in base['features']:
        row = dict(name=feature['name'], category=feature.get('category'), source=feature.get('source_url'),
                   status=m40_class(feature), m40_state=feature.get('x100t_current'), physical='not verified')
        update = updates['features'].get(feature['name'])
        if update:
            row.update({k: v for k, v in update.items() if k in FIELDS})
        rows.append(row)
    names = {r['name'] for r in rows}
    for name, update in updates['added'].items():
        if name in names:
            raise SystemExit('duplicate feature: ' + name)
        rows.append(dict(name=name, category=update.get('category'), source='FujiMod 0.2.2 (supplied review, 2026-11-24)',
                         physical='not verified', **{k: v for k, v in update.items() if k in FIELDS}))
    for unknown in set(updates['features']) - {r['name'] for r in rows}:
        raise SystemExit('update for an unknown feature: ' + unknown)
    for r in rows:
        if r['status'] not in CLASSES:
            raise SystemExit('bad class %r for %s' % (r['status'], r['name']))
    counts = collections.Counter(r['status'] for r in rows)
    out = dict(schema='x100t-feature-inventory-1', milestone='M44', base=str(BASE.relative_to(DEV).as_posix()),
               units=updates['units'], counts={c: counts.get(c, 0) for c in CLASSES}, total=len(rows), features=rows)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(out['total'], out['counts'])


if __name__ == '__main__':
    main()
