# SPDX-License-Identifier: GPL-2.0-or-later
"""M70 upstream integration ledger: M69's generated ledger (reports/m69-prov/integration_ledger.json, 78 records) with only
the records M70 affects updated; every other record is carried unchanged. M70's facts are appended to the M69 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M70 inventory
(reports/m70_tools/inventory.py). No upstream source was copied: M70's tone, NR, film and shutter work is our own
measurement on the experimental emulator; the NR register contract is read from FujiMod's documentation only.
Writes reports/m70-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m70_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m69-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m70-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m70-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M70 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('FILM SIMULATION (refined and added films)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M70: 12 films revalidated on two held-out sensor-side scenes; film fields correct, '
                                       'plan-loaded PROVIA pixel-identical to stock, REALA ACE tone equal to PROVIA, ACROS '
                                       'zero chroma (X100T_M70_FILM_ACCURACY.md)',
                        remaining_work='M70: a reference photograph per film before any table change')),
        inv('TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M70: stock HIGHLIGHT/SHADOW TONE characterized at every value; representation is '
                                       'the still gain table FFF44108-130 (X100T_M70_EXTENDED_TONE.md)',
                        remaining_work='M70: the FujiMod TONE CURVE definition')),
        inv('Extended tone and color steps (half-steps; COLOR beyond ±2)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M70: all ten stock gain-table word sets recorded; steps uneven; FujiMod half-step '
                                       'definition not documented (X100T_M70_EXTENDED_TONE.md)',
                        remaining_work='M70: the FujiMod half-step definition (source or documentation) before any port')),
        inv('NOISE REDUCTION modes'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M70: X100T still engine carries the documented NR-mode register contract at the '
                                       'same addresses; stock NR scales FFF44010; emulator does not model NR pixels '
                                       '(X100T_M70_NOISE_REDUCTION.md)',
                        remaining_work='M70: locate the X100T still-engine word writer; an emulator NR stage or camera '
                                       'evidence to validate pixels')),
        inv('GRAIN TEXTURE'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M70: no definition found (X100T_M70_GRAIN_TEXTURE.md)',
                        remaining_work='M70: a documented TEXTURE definition')),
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
        raise SystemExit('ledger records differ from M69')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M70', 'date': '2026-12-07', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M70)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m70_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m70-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
