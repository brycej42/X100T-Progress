# SPDX-License-Identifier: GPL-2.0-or-later
"""M72 upstream integration ledger: M71's generated ledger (reports/m71-prov/integration_ledger.json, 78 records) with only
the records M72 affects updated; every other record is carried unchanged. M72's facts are appended to the M71 text of the
named fields (APPEND) or replace a field (SET). Local statuses are read from the M72 inventory
(reports/m72_tools/inventory.py). No upstream source was copied: M72's half-step tone is an original definition on stock's
own grid and blend rule; the X70 tone routines were read (the private upstream repository, read only) as reference only.
Writes reports/m72-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m72_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m71-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m72-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m72-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M72 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2)'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M72: stock integers unchanged under the half-step mod: stage A and stage G photographs '
                                       'decode identically at -2..+2 (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md); X70 1.10 '
                                       'carries a byte-identical grid and the same lookup/blend structure '
                                       '(X100T_M72_EXR2_RESEARCH_EXPANSION.md)')),
        inv('Extended tone and color steps (half-steps; COLOR beyond ±2)'): dict(
            SET=dict(existing_tests=TESTS + '; tests/test_m72_half_step_tone.py'),
            APPEND=dict(x100t_evidence='M72: half-step HIGHLIGHT/SHADOW TONE built in the emulator mod (native pickers, Q '
                                       'display, recipes, C1-C7; hooks at the 8 grid-lookup call sites; stock blend at t=64, '
                                       'bilinear for both; keys 0-224); every validly navigated gain table equals the definition (four '
                                       'films, final plan plan-d); JPEG half values between '
                                       'neighbors; RAW unchanged (X100T_M72_HALF_STEP_TONE.md)',
                        remaining_work='M72: COLOR beyond ±2; Q selection by dial (B-11); camera evidence (B-01); FujiMod '
                                       'equivalence not claimed')),
        inv('NOISE REDUCTION modes'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M72: NR 0 -> +2 at the shot changes only FFF44010/14 and one FFF44300 bit; setting '
                                       'changes write nothing until the shot (X100T_M72_NOISE_REDUCTION.md)')),
        inv('RAW CONVERSION additions'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M72: half steps not offered in RAW CONVERSION (no recording field, B-12); the live '
                                       'half step is suspended during development, verified pixel-identical '
                                       '(X100T_M72_TONE_MENU_INTEGRATION.md)')),
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            SET=dict(existing_tests=TESTS),
            APPEND=dict(x100t_evidence='M72: highlight/shadow accept the four half steps; other fractions refused; '
                                       'settings format unchanged (X100T_M72_TONE_RECIPE_COMPATIBILITY.md)')),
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
        raise SystemExit('ledger records differ from M71')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M72', 'date': '2026-12-08', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M72)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m72_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m72-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
