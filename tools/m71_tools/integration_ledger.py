# SPDX-License-Identifier: GPL-2.0-or-later
"""M71 upstream integration ledger: M70's generated ledger (reports/m70-prov/integration_ledger.json, 78 records) with only
the records M71 affects updated; every other record is carried unchanged. M71's facts are appended to the M70 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M71 inventory
(reports/m71_tools/inventory.py). No upstream source was copied: M71's register-writer trace, tone grid decode and half-step
contract are our own static and experimental-emulator work; the X70 aspect contract is read as reference only.
Writes reports/m71-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m71_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m70-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m71-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m71-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M71 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M71: stock writer chain traced: grid lookup 0x93b4cc (0xb6289c), blend 0x109bf18, '
                                       'encoder 0x93d93c, group 0x93dc34, copy 0x97dff4 at shot time; HL +2 changes only '
                                       'FFF44108/120-130 (X100T_M71_REGISTER_WRITERS.md)')),
        inv('Extended tone and color steps (half-steps; COLOR beyond ±2)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M71: original half-step contract defined on decoded 13-bit fields with the stock '
                                       'blend rule at t=64; host checks pass; not built (X100T_M71_EXTENDED_TONE.md)',
                        remaining_work='M71: a mod-owned half-step setting, a hook on 0x93b4cc, emulator pixel validation')),
        inv('NOISE REDUCTION modes'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M71: X100T still-engine NR writer located (0x93df08 -> 0x97dff4); emulator '
                                       'retains but does not apply spatial-filter words (X100T_M71_NOISE_REDUCTION.md)',
                        remaining_work='M71: an emulator NR stage or camera evidence before any mode')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M71: X70 encoder-crop contract recorded as reference; X100T warp-descriptor site '
                                       'not located (X100T_M71_SHAPE_ASPECT.md)',
                        remaining_work='M71: the X100T image-warp descriptor and Exif dimension writers')),
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M71: no stock text-entry host with a caller buffer found (X100T_M71_NATIVE_KEYBOARD.md)')),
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
        raise SystemExit('ledger records differ from M70')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M71', 'date': '2026-12-07', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M71)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m71_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m71-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
