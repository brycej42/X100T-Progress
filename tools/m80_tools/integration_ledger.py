# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 upstream integration ledger: M79's generated ledger (reports/m79-prov/integration_ledger.json, 78 records) with only
the records M80 affects updated; every other record is carried unchanged. M80's facts are appended to the M79 text of the
named fields (APPEND). Local statuses are read from the M80 inventory (reports/m80_tools/inventory.py). M80 adapts one
upstream file, a private upstream change's playback identity (mod/x100t_playback.c, X100T_M80_NATIVE_PLAYBACK.md).
Writes reports/m80-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m80_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m79-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m80-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m80-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M80 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('RAW CONVERSION additions'): dict(
            APPEND=dict(x100t_evidence='M80: playback decides with the allowed-pairs table 0x1e947b4 in overlay 4b (M79\'s 0x1390bc0 '
                        'is the wireless/print classifier); a private upstream change (4edb3aab) adapted as opt-in hooks: RAW icon and RAW '
                        'CONVERSION for all 18 added sizes; a 65:24 RAF develops as 3:2 (X100T_M80_NATIVE_PLAYBACK.md)',
                        remaining_work='M80: crop RESIZE stall (B-21) before the hooks can be on by default')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            APPEND=dict(x100t_evidence='M80: playback identity restored behind X100T_PLAYBACK=1; RESIZE of added sizes stalls (B-21); '
                        'RAF kept stock 3:2 (X100T_M80_RAF_COMPATIBILITY.md)')),
        'M61-D-01': dict(APPEND=dict(x100t_evidence='M80: our runner cannot attach upstream\'s virtual PC on build 9 (B-23); '
                                     'the build 9 runner blocks in Board.screenshot after AUTO POWER OFF (B-22) '
                                     '(X100T_M80_PC_AUTO_SAVE.md, X100T_M80_BUILD9_RUNNER.md)')),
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
        raise SystemExit('ledger records differ from M79')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M80', 'date': '2026-12-15', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M80)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m80_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m80-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
