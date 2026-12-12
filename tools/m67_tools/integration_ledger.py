# SPDX-License-Identifier: GPL-2.0-or-later
"""M67 upstream integration ledger: M66's generated ledger (reports/m66-prov/integration_ledger.json, 78 records) with only
the records M67 affects updated; every other record is carried unchanged. M67's facts are appended to the M66 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M67 inventory
(reports/m67_tools/inventory.py). No upstream source was copied: M67's conversion, card identity, active recipe and
aspect work is our own (X100T_M67_UPSTREAM_RECONCILIATION.md).

Writes reports/m67-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m67_tools/integration_ledger.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)

BASE = ROOT / 'reports/m66-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m67-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m67-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M67 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('Card films (films on SD card)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M67: card film identity, 6 cases (X100T_M67_CARD_FILM_IDENTITY.md): the RAF records '
                                       'the slot, not the film; an emptied or unreadable slot develops stock PROVIA, silent on '
                                       'RAW CONVERSION\'s list',
                        remaining_work='M67: a film identity at capture (needs a RAF storage contract) and a refusal or '
                                       'disclosure on RAW CONVERSION\'s list')),
        inv('RAW CONVERSION additions'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M67: conversion always 4896 x 3264 for all 9 shot sizes; effect matrix 5 of 13 '
                                       '(GRAIN, LIGHT LEAKS, FILM BORDERS applied; DATE STAMP not applied by design; OFF), '
                                       'partial: HALATION and CLARITY not applied, COLOR CHROME and FX BLUE not demonstrated, '
                                       'EXPIRED, NEGATIVE, MONOCHROMATIC COLOR and combined not written before the emulated '
                                       'auto power-off (X100T_M67_RAW_CONVERSION_GEOMETRY.md, X100T_M67_RAW_CONVERSION_EFFECTS.md)',
                        remaining_work='M67: the lease in the conversion pass (HALATION, CLARITY); a scene with saturated '
                                       'color and highlights; heavy passes past the auto power-off')),
        inv('AUTO-UPDATE CURRENT / SAVE ALL / SAVE CURRENT AS NEW'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M67: a session-only active recipe, UNSELECT RECIPE and COMPARE WITH CURRENT, 12 of 12 '
                                       'approved-emulator runs (X100T_M67_ACTIVE_RECIPE.md, X100T_M67_RECIPE_COMPARISON.md); '
                                       'AUTO-UPDATE still deferred',
                        integration_status='M67: UNSELECT and COMPARE WITH CURRENT implemented (our own)',
                        remaining_work='M67: a persisted, card-bound recipe reference before any AUTO-UPDATE')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M67: stock crops the encode via the request window from a 4896 x 3264 packet; the '
                                       'upstream-reported addresses were checked statically only; a private upstream change not used (X70 '
                                       'offsets on the X100T) (X100T_M67_SHAPE_ASPECT.md)',
                        remaining_work='M67: the full request diff of a 16:9 shot; EXIF and preview sizes; overlay 48 '
                                       'residency')),
        inv('NOISE REDUCTION modes'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(integration_status='M67: a private upstream change head 2074dacc still open draft, blocked on a private upstream change; not used '
                                           '(X100T_M67_UPSTREAM_RECONCILIATION.md)')),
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
        raise SystemExit('ledger records differ from M66')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M67', 'date': '2026-12-07', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M67)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m67_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m67-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
