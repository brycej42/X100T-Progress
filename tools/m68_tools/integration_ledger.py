# SPDX-License-Identifier: GPL-2.0-or-later
"""M68 upstream integration ledger: M67's generated ledger (reports/m67-prov/integration_ledger.json, 78 records) with only
the records M68 affects updated; every other record is carried unchanged. M68's facts are appended to the M67 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M68 inventory
(reports/m68_tools/inventory.py). No upstream source was copied: M68's conversion, memory, card fallback and stock-control
work is our own measurement.

Writes reports/m68-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m68_tools/integration_ledger.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)

BASE = ROOT / 'reports/m67-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m68-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m68-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M68 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('RAW CONVERSION additions'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M68: the M67 power-offs were a lost STORE key, then stock AUTO POWER OFF; with the '
                                       'corrected harness every conversion wrote its JPEG. Applied: GRAIN, LIGHT LEAKS, EXPIRED, '
                                       'FILM BORDERS, NEGATIVE (once), MONOCHROMATIC COLOR, COLOR CHROME, FX BLUE (spatial scene '
                                       'RAF); HALATION and CLARITY blocked (X100T_M68_RAW_CONVERSION_COMPLETION.md, '
                                       'X100T_M68_RAW_CONVERSION_EFFECTS.md)',
                        remaining_work='M68: a verified scratch for HALATION and CLARITY in a conversion (the record group '
                                       'has one reserved slot, X100T_M68_CONVERSION_MEMORY.md)')),
        inv('Card films (films on SD card)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M68: fallback located at the stock FilmMode map default 0x1d0273c (-1); no visible '
                                       'refusal installed (X100T_M68_CARD_FILM_FALLBACK.md)',
                        remaining_work='M68: a stock refusal or message path on the RAW CONVERSION list')),
        inv('NOISE REDUCTION modes'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M68: stock NR and HIGHLIGHT TONE fields are not read during a shot; imaging consumes '
                                       'the converted values of the setters (X100T_M68_EXTENDED_TONE_NR.md)',
                        remaining_work='M68: the converted parameter of the setters (destination, format)')),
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
        raise SystemExit('ledger records differ from M67')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M68', 'date': '2026-12-07', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M68)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m68_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m68-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
