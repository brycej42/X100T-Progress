# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 upstream integration ledger: M82's generated ledger (reports/m82-prov/integration_ledger.json, 80 records) with only
the records M83 affects updated and one record added (M83-R-01, a private upstream change's EXR II kernel IT-state correction, adapted
for Thumb images only); every other record is carried unchanged. M83's facts are appended to the earlier text of the named
fields (APPEND) or replace them (SET). Local statuses of INV records are read from the M83 inventory
(reports/m83_tools/inventory.py).
Writes reports/m83-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m83_tools/integration_ledger.py"""
import json
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from m83_tools import DEV as ROOT  # noqa: E402  (installs the write guard)
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m82-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m83-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m83-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('Recipes: library of up to 255 named recipes, 7 favorites on C1-C7'): dict(
            APPEND=dict(x100t_evidence='M83: B-26 resolved in emulation: FujiMod\'s tone_effects list parsed, partial recipes listed '
                        'and applied, DUPLICATE byte-identical, cold boot lists the copy (X100T_M83_PARTIAL_RECIPES.md)',
                        remaining_work='M83: RENAME with a partial recipe natively; a cold boot with a partial favorite assigned')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            APPEND=dict(x100t_evidence='M83: RESIZE for all 36 added-size transitions, a 13-file mixed card cold-booted with '
                        'per-frame screens, PROTECT, malformed files; hooks qualified in emulation (X100T_M83_NATIVE_PLAYBACK.md)',
                        remaining_work='M83: default activation, which needs the default configuration requalified with the hooks')),
        inv('RAW CONVERSION additions'): dict(
            APPEND=dict(x100t_evidence='M83: stock develops S 16:9 and S 1:1 to L 3:2 as well (X100T_M83_NATIVE_PLAYBACK.md)')),
        inv('NOISE REDUCTION modes'): dict(
            APPEND=dict(x100t_evidence='M83: a private upstream change\'s +0x48C field verified (one word, level + 2) (X100T_M83_NOISE_REDUCTION.md)')),
        inv('CUSTOM SETTINGS BKT'): dict(
            APPEND=dict(x100t_evidence='M83: a private upstream change drive root 0x77 = 0xa9f944 and the +0x16BC counter verified statically '
                        '(X100T_M83_CUSTOM_SETTINGS_BKT.md)')),
        inv('FRAMING GUIDELINE (grids, golden ratio/spiral, dynamic symmetry)'): dict(
            APPEND=dict(x100t_evidence='M83: overlay_draw_canvas_packet = X100T 0x19aba94; stock grid bodies reached natively, no '
                        'visible guide (B-15 narrowed) (X100T_M83_NATIVE_FRAMING.md)')),
    }


ADDED = [dict(
    id='M83-R-01', feature='EXR II kernel exception return keeps Thumb-2 IT state (msr spsr_cxsf)', local_status='EMULATOR VERIFIED',
    upstream_developer='Christopher Rudmin (Christopherru)', repository='the private upstream repository (a private upstream change)', source_revision='9fc62d7a',
    relevant_files='kernel words at 0x40360, 0x438f4, 0xd0360, 0xd38f4 (X100T 1.11)', license='as the private upstream repository',
    permissions='read-only fetch (M77 authorization)', local_use_rights='research adaptation',
    redistribution_rights='not redistributed', dependencies='X100T_THUMB (opt-in Thumb-2 files)', cameras='X100T 1.11 (same words in X70 1.10, X-E2S 1.11)',
    x100t_evidence='the four stock words are msr spsr_cf, rN followed by the exception return; install() checks each and, for '
    'Thumb images only, writes msr spsr_cxsf, rN; native peeks read the corrected words in every Thumb run and the stock words '
    'in ARM runs (X100T_M83_THUMB2_QUALIFICATION.md)', upstream_defects='none found',
    native_ui='none', persistent_settings='none', recipe_compatibility='not applicable', runtime_memory='none',
    capture_pipeline='not applicable', existing_tests='upstream walkthroughs',
    required_tests='tests/test_m83_evidence.py (stock words, native peeks); camera (B-01)',
    approach='B', approach_reason='the same four words exist on the X100T; only the correction is adapted, not the upstream build',
    classification='AUTHORIZED FOR LOCAL USE ONLY', source_available_locally='yes (upstream-m77 clone, refs/m83/pr3973)',
    integration_status='opt-in with X100T_THUMB; ARM images keep the stock words', remaining_work='camera (B-01)')]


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
    if sorted(changed) != sorted(todo) or len(rows) != 80:
        raise SystemExit('ledger records differ from M82')
    for a in ADDED:
        if set(a) != set(base['records'][0]):
            raise SystemExit('added record fields differ: %s' % sorted(set(a) ^ set(base['records'][0])))
    rows += ADDED
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M83', 'date': '2026-12-17', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'added': [a['id'] for a in ADDED], 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M83)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m83_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m83-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
