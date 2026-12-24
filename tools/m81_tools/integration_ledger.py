# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 upstream integration ledger: M80's generated ledger (reports/m80-prov/integration_ledger.json, 78 records) with only
the records M81 affects updated and one record added (M81-E-01, SMOOTH SKIN); every other record is carried unchanged.
M81's facts are appended to the earlier text of the named fields (APPEND). Local statuses are read from the M81 inventory
(reports/m81_tools/inventory.py). M81 adapts a private upstream change's RAFData idea (4edb3aab, mod/x100t_raf_geometry.c) and copies
a private upstream change's SMOOTH SKIN engine unchanged (d41ebb72, adapted/upstream-m81/smooth-skin).
Writes reports/m81-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m81_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m80-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m81-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m81-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M81 final)'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('RAW CONVERSION additions'): dict(
            APPEND=dict(x100t_evidence='M81: with the hooks, RAW CONVERSION of an added size and of a RAF with the M81 RAFData '
                        'rewrite develops 4896x3264 in the emulator, as stock 16:9 does (B-25, X100T_M81_RAF_GEOMETRY.md)',
                        remaining_work='M81: settle RAW CONVERSION for added sizes (grey it or retain the crop) before default '
                        'activation (X100T_M81_PLAYBACK_ACTIVATION.md)')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            APPEND=dict(x100t_evidence='M81: RESIZE of added sizes completes (B-21 resolved: encoder size index hook); CROP '
                        'verified at L 3:2 and 65:24; a private upstream change RAFData idea (4edb3aab) adapted as an opt-in letterbox '
                        'rewrite for wide aspects (X100T_M81_NATIVE_RESIZE.md, X100T_M81_NATIVE_CROP.md, '
                        'X100T_M81_RAF_GEOMETRY.md)')),
        'M61-D-01': dict(APPEND=dict(x100t_evidence='M81: PC AUTO SAVE ran through upstream\'s Rust harness (nested '
                                     'access_point.pc; B-23 corrected) with genuine X100T photos and RAF, 6 of 6 '
                                     'byte-identical; build 10 checks power before screenshots (B-22 resolved); smartphone '
                                     'blocked at MT5931 P2P device mode (B-24) (X100T_M81_PC_AUTO_SAVE.md, '
                                     'X100T_M81_SMARTPHONE.md)')),
    }


ADDED = [dict(
    id='M81-E-01', feature='SMOOTH SKIN (single-core still pass)', local_status='DEVELOPMENT ONLY',
    upstream_developer='Christopher Rudmin (Christopherru)', repository='the private upstream repository (a private upstream change)', source_revision='d41ebb72',
    relevant_files='decomp/mods/lib/smooth-skin/smooth_skin.c, smooth_skin_row.S, include/x70_smooth_skin.h, '
                   'tests/smooth_skin_model.py', license='as the private upstream repository', permissions='read-only fetch (M77 authorization)',
    local_use_rights='research adaptation', redistribution_rights='not redistributed', dependencies='fx_memory lease',
    cameras='X70 upstream; X100T development build', x100t_evidence='engine copied unchanged (four SHA-256s pinned in '
    'tests/test_m81_dev_switches.py); called from the X100T still pass under X100T_SMOOTH_SKIN_LEVEL; WEAK/STRONG texture '
    'reduction tracks upstream\'s model; +5,744 B code; lease scratch 95,264 B (X100T_M81_SMOOTH_SKIN.md)',
    upstream_defects='none found', native_ui='none (no menu item; level set at build time)', persistent_settings='none',
    recipe_compatibility='not stored in recipes', runtime_memory='95,240 B lease scratch; no new full-resolution buffer',
    capture_pipeline='after VIGNETTE, before grain; skipped in RAW CONVERSION (no lease)', existing_tests='upstream model',
    required_tests='native menu, recipe field, camera (B-01)', approach='copy unchanged, adapt the call site',
    approach_reason='the engine is camera-independent C and assembly', classification='DEVELOPMENT ONLY',
    source_available_locally='yes (adapted/upstream-m81/smooth-skin)', integration_status='development build only',
    remaining_work='native menu item and recipe field; two-core variant (25beeb75) not adapted')]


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
        raise SystemExit('ledger records differ from M80')
    for a in ADDED:
        if set(a) != set(base['records'][0]):
            raise SystemExit('added record fields differ')
    rows += ADDED
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M81', 'date': '2026-12-16', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'added': [a['id'] for a in ADDED], 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M81)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m81_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m81-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
