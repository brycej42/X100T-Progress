# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 upstream integration ledger: M81's generated ledger (reports/m81-prov/integration_ledger.json, 79 records) with only
the records M82 affects updated and one record added (M82-R-01, a private upstream change's X100T input setter pairs as verified facts);
every other record is carried unchanged. M82's facts are appended to the earlier text of the named fields (APPEND) or
replace them (SET). Local statuses of INV records are read from the M82 inventory (reports/m82_tools/inventory.py).
M82 makes SMOOTH SKIN (M81-E-01, a private upstream change d41ebb72, engine unchanged) a native setting with FujiMod's smooth_skin
recipe key (a private upstream change c7d37600 schema).
Writes reports/m82-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m82_tools/integration_ledger.py"""
import json
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)
BASE = ROOT / 'reports/m81-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m82-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m82-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'


def inv(name):
    """The INV id of an inventory entry by its name (INV-n is entry n, as M64)."""
    names = [r['name'] for r in json.loads(INVENTORY.read_text(encoding='utf-8'))['features']]
    return f'INV-{names.index(name) + 1:02d}'


def updates():
    return {
        inv('RAW CONVERSION additions'): dict(
            APPEND=dict(x100t_evidence='M82: stock 1.11 develops 16:9 and 1:1 originals to L 3:2 as well, so the hooks\' '
                        'result is native-compatible (B-25 resolved, X100T_M82_STOCK_RAW_BEHAVIOR.md)',
                        remaining_work='M82: crop-preserving development is optional and deferred')),
        inv('ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide)'): dict(
            APPEND=dict(x100t_evidence='M82: CROP from all 18 added sizes, ERASE FRAME and a mixed card with the opt-in hooks; '
                        'hook words verified against the firmware (X100T_M82_PLAYBACK_ACTIVATION.md)',
                        remaining_work='M82: cold boot and PROTECT with the hooks before default activation')),
        'M81-E-01': dict(
            SET=dict(local_status='EMULATOR VERIFIED', native_ui='CREATIVE EFFECTS > SMOOTH SKIN EFFECT (OFF, WEAK, STRONG), setting 0x413',
                     persistent_settings='format 3 value 23 (no new record); C1-C7; FILM EFFECTS RESET',
                     recipe_compatibility='FujiMod key smooth_skin (off, weak, strong; a private upstream change schema); COMPARE item SMOOTH SKIN',
                     integration_status='default build, OFF by default',
                     required_tests='real portrait input; camera (B-01)',
                     remaining_work='real portrait validation; two-core variant (25beeb75) not adapted'),
            APPEND=dict(x100t_evidence='M82: native setting; menu, persistence across a cold boot, reset, C1, recipe apply and '
                        'save, COMPARE verified by native keys; natively chosen levels reproduce M81\'s development-build pixels '
                        'exactly; RAW CONVERSION reports status 6 and leaves pixels unchanged (X100T_M82_SMOOTH_SKIN.md)')),
    }


ADDED = [dict(
    id='M82-R-01', feature='X100T 1.11 ui_input setter pairs (by trace string)', local_status='REFERENCE ONLY',
    upstream_developer='itsties (Ties)', repository='the private upstream repository (a private upstream change)', source_revision='c7d37600 (f54e6f87)',
    relevant_files='firmware/x100t/1.11/facts.json, decomp/firmwares/x100t-111/*.tsv', license='as the private upstream repository',
    permissions='read-only fetch (M77 authorization)', local_use_rights='research reference',
    redistribution_rights='not redistributed', dependencies='none', cameras='X100T 1.11',
    x100t_evidence='all 84 pairs verified by unique trace string in X100T 1.11; our 11 overlay overrides agree '
    '(X100T_M82_SETTER_AUDIT.md)', upstream_defects='none found', native_ui='none', persistent_settings='none',
    recipe_compatibility='not applicable', runtime_memory='none', capture_pipeline='not applicable',
    existing_tests='upstream walkthroughs', required_tests='tests/test_m82_evidence.py (recorded audit)',
    approach='E', approach_reason='the mod calls no setter by address; facts recorded, nothing adopted',
    classification='REFERENCE ONLY', source_available_locally='yes (m59-experimental/m82/pr3833)',
    integration_status='reference only', remaining_work='none')]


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
    if sorted(changed) != sorted(todo) or len(rows) != 79:
        raise SystemExit('ledger records differ from M81')
    for a in ADDED:
        if set(a) != set(base['records'][0]):
            raise SystemExit('added record fields differ: %s' % sorted(set(a) ^ set(base['records'][0])))
    rows += ADDED
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M82', 'date': '2026-12-16', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'added': [a['id'] for a in ADDED], 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M82)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m82_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m82-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
