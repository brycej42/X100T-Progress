# SPDX-License-Identifier: GPL-2.0-or-later
"""M73 upstream integration ledger: M72's generated ledger (reports/m72-prov/integration_ledger.json, 78 records) with only
the records M73 affects updated; every other record is carried unchanged. M73's facts are appended to the M72 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M73 inventory
(reports/m73_tools/inventory.py). No upstream source was copied: M73's recipe cursor is an independent implementation of documented
FujiMod behavior; the X70 routines and READMEs were read (the private upstream repository, read only) as reference only.
Writes reports/m73-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m73_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m72-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m73-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m73-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M73 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2)'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m73_tone_keys_and_recipe_cursor.py'),
            APPEND=dict(x100t_evidence='M73: grid key layout decoded from the firmware tables (cfg[T[(code-1)*6+variant]], '
                                       'variant = development DR); stock stage A at DR200/400/AUTO equals the definition; '
                                       'X70 FUN_0109c814 has the same structure (X100T_M73_TONE_TABLE_VARIANTS.md, '
                                       'X100T_M73_EXR2_RECONCILIATION.md)')),
        inv('Extended tone and color steps (half-steps; COLOR beyond ±2)'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m72_half_step_tone.py; tests/test_m73_tone_keys_and_recipe_cursor.py'),
            APPEND=dict(x100t_evidence='M73: qualified at DR AUTO/200/400 (variants 1-3), ISO 400-3200 and all 20 built-in '
                                       'films; Q selection by the command dial (11 runs); recipes and stale-half clearing; '
                                       'RAW CFA identical; CL burst frames all carry the half step '
                                       '(X100T_M73_TONE_QUALIFICATION.md, X100T_M73_Q_FN_INTEGRATION.md)',
                        remaining_work='M73: COLOR beyond ±2; card films and variant 0 untested; RAW CONVERSION fractional '
                                       'selection (B-12); camera evidence (B-01); FujiMod equivalence not claimed')),
        inv('NOISE REDUCTION modes'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M73: stock NR -2..+2 at ISO 200/800/3200 traced (FFF44010/14 strength, FFF44300 '
                                       'bit 16); the X70 named-mode words are all programmed on the X100T; no mode built; '
                                       'Level 4 blocked by the unmodeled spatial filter (X100T_M73_NOISE_REDUCTION.md)')),
        inv('RAW CONVERSION additions'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M73: conversion-only fractional selection investigated, feasible in outline, not '
                                       'implemented (X100T_M73_TONE_RAW_CONVERSION.md)')),
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m73_tone_keys_and_recipe_cursor.py'),
            APPEND=dict(x100t_evidence="M73: RECIPES opens on the active recipe (FujiMod's documented behavior, implemented "
                                       "independently through stock's setting-to-key translation; plan-f) "
                                       '(X100T_M73_RECIPE_IMPROVEMENTS.md)')),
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
        raise SystemExit('ledger records differ from M72')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M73', 'date': '2026-12-08', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M73)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m73_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m73-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
