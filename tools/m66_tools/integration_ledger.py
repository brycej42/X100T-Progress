# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 upstream integration ledger: M65's generated ledger (reports/m65-prov/integration_ledger.json, 78 records) with only
the records M66 affects updated (INV-06, INV-09, INV-18, INV-20, INV-23, INV-27, INV-34, M61-A-07, M61-B-01); every other
record is carried unchanged. Local statuses are read from the M66 inventory (reports/m66_tools/inventory.py). No
upstream source was copied: M66's RAW CONVERSION, SETTING CONTROL and tracing work is our own.

Writes reports/m66-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m66_tools/integration_ledger.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)

BASE = ROOT / 'reports/m65-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m66-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m66-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M66 final)'
RAW_FILES = ('ours: mod/x100t_fx_settings.c (x100t_raw_commit, x100t_raw_key, x100t_raw_tag), mod/x100t_still_entry.S '
             '(RAW entries, conversion mark), mod/x100t_still_effects.c (conversion pass), src/x100t_dev/fx_menu.py '
             '(raw_conversion_choices, card rows); tests/test_m65_raw_conversion.py, tests/test_m66_raw_conversion.py; '
             'a private upstream change\'s files were not used')

UPDATES = {
    'INV-06': dict(
        x100t_evidence='EMULATOR: 16 card films 200-215, full lifecycle (tracker F11); HOST: editor writes card films. M66: card '
                       'films in RAW CONVERSION and AS SHOT of a card shot, 7 of 7 experimental checks pixel-identical to the '
                       'camera\'s shots (X100T_M66_CARD_FILM_RAW_CONVERSION.md)',
        existing_tests=TESTS,
        integration_status='retained; M66: offered in RAW CONVERSION (X100T_M66_CARD_FILM_RAW_CONVERSION.md)'),
    'INV-09': dict(
        capture_pipeline='still pass; M66: one pass per RAW CONVERSION (L 3:2)',
        existing_tests=TESTS,
        integration_status='retained unchanged (engine unmodified); M66: applied in RAW CONVERSION by our conversion pass '
                           '(X100T_M66_RAW_CONVERSION_EFFECTS.md)'),
    'INV-18': dict(
        x100t_evidence='M48: half steps not established (X100T_M48_EXTENDED_SETTINGS.md); M66: HIGHLIGHT 0x1a6 and SHADOW 0x1a7 '
                       'cached as indexes at 0x152f3f4 and 0x152f420 by 0x107df0c case 0x50; consumer not traced '
                       '(X100T_M66_EXTENDED_TONE.md)',
        existing_tests=TESTS,
        approach_reason='no upstream implementation named; the stock contract for a half step is not established',
        integration_status='not started (investigated M66)',
        remaining_work='trace the consumer of 0x152f3f4/0x152f420 and the curve tables; measure curves before any value is '
                       'offered'),
    'INV-20': dict(
        x100t_evidence='M48: the emulator does not model NR pixel processing (stock -2, 0, +2 pixel-identical); M66: setting '
                       '0x16e cached at 0x152f424 by 0x107df0c case 0x50; NR stage parameters not traced '
                       '(X100T_M66_NOISE_REDUCTION.md)',
        existing_tests=TESTS,
        approach_reason='a private upstream change not available locally, permission unknown; +0x48c and menu key 0x1f not re-verified; no '
                        'verifiable output, so no NR menu was added',
        remaining_work='trace 0x152f424\'s consumer and the NR parameter block; a way to verify NR output; a private upstream change permission'),
    'INV-23': dict(
        relevant_files=RAW_FILES,
        x100t_evidence='M65: nine added films, explicit and AS SHOT, 21 of 21 experimental checks (X100T_M65_RAW_CONVERSION.md). '
                       'M66: card films and AS SHOT of card shots 7 of 7; WB SHIFT on PROVIA, a second stock film, ETERNA and '
                       'ACROS (MakerNote 0x100a = shift x 20); the mod\'s live effects once per conversion, 4 of 4; traced by '
                       'our own runs (m66-e-beginlog, m66-e-begindump, m66-w-probe)',
        existing_tests=TESTS,
        approach_reason='independent implementation from our own traces; a private upstream change (Ties) remains permission unknown and was not '
                        'used; verified only in the experimental emulator (the approved emulator refuses the screen)',
        integration_status='M65: added films, AS SHOT; M66: card films, WB SHIFT verified, conversion effects '
                           '(X100T_M66_CARD_FILM_RAW_CONVERSION.md, X100T_M66_RAW_CONVERSION_EFFECTS.md)',
        remaining_work='approved-emulator exercise (refused screen, M62); per-conversion effect rows; sizes other than L 3:2; '
                       'hidden Neutral; physical verification (NO-GO)'),
    'INV-27': dict(
        x100t_evidence='M64: UPDATE RECIPE (X100T_M64_RECIPE_UPDATE.md); M66: SETTING CONTROL keeps GLOBAL values out of '
                       'C1-C7 recall, RECIPES apply, C1-C7 save and UPDATE RECIPE (9 of 9 approved-emulator runs); '
                       'AUTO-UPDATE CURRENT deferred: no current-recipe selection exists (X100T_M66_RECIPE_MANAGEMENT.md)',
        existing_tests=TESTS,
        integration_status='not started for AUTO-UPDATE (deferred, not silently enabled); UPDATE RECIPE (M64) and SETTING '
                           'CONTROL (M66) are our own',
        remaining_work='a current-recipe reference in settings format 3, UNSELECT, COMPARE WITH CURRENT, then AUTO-UPDATE with '
                       'an explicit opt-in'),
    'INV-34': dict(
        x100t_evidence='M64: GRID 9, GRID 24 and HD FRAMING selected and stored natively (experimental); M65: stored at '
                       '0xc97bb1 (set 0), never read in live view; M66: "event 0x50" is the setting apply dispatcher '
                       '0x107df0c, whose case 0x50 caches imaging settings and returns for FRAMING 0xe2; no getter reads 0xe2 '
                       '(X100T_M66_HANDOFF.md, Track E)',
        existing_tests=TESTS,
        remaining_work='find the live-view reader of 0xc97bb1 (a runtime watch, not an event consumer) and the overlay plane; '
                       'GOLDEN RATIO only after that'),
    'M61-A-07': dict(
        source_revision='not used: implemented independently from FujiMod\'s manual',
        relevant_files='ours: mod/x100t_fx_settings.c (policies), mod/x100t_fx_profiles.c (publish_owned, store_owned), '
                       'mod/x100t_fx_recipes.c (fx_library_apply, serialize_titled), src/x100t_dev/fx_menu.py (SETTING '
                       'CONTROL page); tests/test_m66_setting_control.py',
        x100t_evidence='M66: 9 of 9 approved-emulator runs, host state machine (X100T_M66_RECIPE_SETTING_CONTROL.md)',
        existing_tests=TESTS,
        approach='D',
        approach_reason='independent implementation from FujiMod\'s public manual; no upstream source located or used',
        integration_status='M66: implemented, approved-emulator verified (X100T_M66_RECIPE_SETTING_CONTROL.md)',
        remaining_work='physical verification (NO-GO)'),
    'M61-B-01': dict(
        existing_tests=TESTS,
        integration_status='M64: shooting WB SHIFT verified on the approved emulator (X100T_M64_WB_SHIFT.md); M66: RAW CONVERSION '
                           'WB SHIFT verified in the experimental emulator on PROVIA, a second stock film, ETERNA and ACROS; no '
                           'code needed and none taken from upstream (X100T_M66_CARD_FILM_RAW_CONVERSION.md)',
        remaining_work='upstream source permission (not needed); physical verification (NO-GO)'),
}


def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    inventory = {i + 1: r for i, r in enumerate(json.loads(INVENTORY.read_text(encoding='utf-8'))['features'])}   # INV-n: entry n, as M64
    rows, changed = [], []
    for r in base['records']:
        r = dict(r)
        if r['id'] in UPDATES:
            unknown = set(UPDATES[r['id']]) - set(m64.FIELDS)
            if unknown:
                raise SystemExit('unknown fields %s' % sorted(unknown))
            r.update(UPDATES[r['id']])
            changed.append(r['id'])
        if r['id'].startswith('INV-'):
            r['local_status'] = inventory[int(r['id'][4:])]['status']
        rows.append(r)
    if sorted(changed) != sorted(UPDATES) or len(rows) != 78:
        raise SystemExit('ledger records differ from M65')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M66', 'date': '2026-12-06', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M66)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m66_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m66-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
