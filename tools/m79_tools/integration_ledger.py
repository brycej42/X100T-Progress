# SPDX-License-Identifier: GPL-2.0-or-later
"""M79 upstream integration ledger: M78's generated ledger (reports/m78-prov/integration_ledger.json, 78 records) with only
the records M79 affects updated; every other record is carried unchanged. M79's facts are appended to the M78 text of the
named fields (APPEND). Local statuses are read from the M79 inventory (reports/m79_tools/inventory.py). M79 copies no new
upstream engine; VIGNETTE (not an inventory entry) is reported in X100T_M79_NATIVE_VIGNETTE.md.
Writes reports/m79-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m79_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m78-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m79-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m79-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M79 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('RAW CONVERSION additions'): dict(
            APPEND=dict(x100t_evidence='M79: stock classifies playback frames by decoded SOF size against its 61-row table '
                        '(0x1390bc0); L 65:24 absent, so RAW CONVERSION is greyed; reproduced on pure stock card files '
                        '(X100T_M79_PLAYBACK_GEOMETRY.md)', remaining_work='M79: an extended size table (hook) is an M80 item')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            APPEND=dict(x100t_evidence='M79: added sizes other than M 4:3 are absent from stock playback\'s size table '
                        '(X100T_M79_PLAYBACK_GEOMETRY.md)')),
        inv('CHECK FOR UPDATES (Wi-Fi)'): dict(
            APPEND=dict(x100t_evidence='M79: B-20 is stock AUTO POWER OFF (2 MIN default), not an emulator defect; upstream\'s '
                        'X100T PC AUTO SAVE test passes on candidate build 9 (FujiMod main 406f443d) '
                        '(X100T_M79_B20_POWER_STATE.md, X100T_M79_WIRELESS.md)')),
        'M61-D-01': dict(APPEND=dict(x100t_evidence='M79: PC AUTO SAVE photo retrieved by upstream\'s own X100T test on '
                                     'candidate build 9 (loopback, synthetic addresses); B-20 closed as stock AUTO POWER OFF '
                                     '(X100T_M79_WIRELESS.md, X100T_M79_B20_POWER_STATE.md)',
                                     remaining_work='M79: smartphone workflow not exercised; PC AUTO SAVE in our runner with '
                                     'AUTO POWER OFF OFF, and with mod outputs, not yet run')),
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
        raise SystemExit('ledger records differ from M78')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M79', 'date': '2026-12-15', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M79)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m79_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m79-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
