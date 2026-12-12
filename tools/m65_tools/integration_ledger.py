# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 upstream integration ledger: M64's generated ledger (reports/m64-prov/integration_ledger.json, 78 records)
with only the records M65 affects updated (INV-12, INV-23, INV-24, INV-34); every other record is carried unchanged.
Local statuses are read from the M65 inventory (reports/m65_tools/inventory.py). No upstream source was copied; M65's
RAW CONVERSION work is our own, from our own traces in the experimental emulator.

Writes reports/m65-prov/integration_ledger.json and X100T_UPSTREAM_INTEGRATION_LEDGER.md (both generated; edit this file).
Usage: python reports/m65_tools/integration_ledger.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reports'))
from m64_tools import integration_ledger as m64  # noqa: E402  (fields, classes, approaches, the markdown form)

BASE = ROOT / 'reports/m64-prov/integration_ledger.json'
INVENTORY = ROOT / 'reports/m65-prov/feature_inventory.generated.json'
OUT_JSON = ROOT / 'reports/m65-prov/integration_ledger.json'
OUT_MD = ROOT / 'X100T_UPSTREAM_INTEGRATION_LEDGER.md'
TESTS = 'approved regression (M65 final)'

UPDATES = {
    'INV-12': dict(
        x100t_evidence='M64: host word-exact against upstream for all 361 settings; toned ACROS, MONOCHROME and its filters with '
                       'decoded Y identical (M62 static register table recorded). M65: the row is dimmed for color films and '
                       'SEPIA by stock\'s row state 0x10857a0, values kept (33 of 33 approved-emulator checks)',
        existing_tests=TESTS,
        integration_status='M64: native page, settings, recipes, C1-C7; 95 of 95 emulator checks '
                           '(X100T_M64_MONOCHROMATIC_COLOR.md); M65: availability by film (X100T_M65_MONOCHROMATIC_AVAILABILITY.md)',
        remaining_work='physical verification (NO-GO)'),
    'INV-23': dict(
        relevant_files='ours: mod/x100t_fx_settings.c (x100t_raw_commit, x100t_raw_key, x100t_raw_tag), mod/x100t_still_entry.S '
                       '(four RAW entries), src/x100t_dev/fx_menu.py (raw_conversion_choices), src/x100t_dev/still_effects.py; '
                       'tests/test_m65_raw_conversion.py; a private upstream change\'s files were not used',
        x100t_evidence='M62: stock RAW CONVERSION driven natively in experimental build 4; M65: picker node 0xaa6b58 (setting '
                       '0x2d9), commit 0x1074668, development 0x1d2dfbc, value case 0x108da38 and the MakerNote FilmMode map '
                       '0x1d02660-0x1d02744 traced by our own watches (runs m65-r-trace1-4, m65-b-aswatch1-3); the picker '
                       'step at controller +0x11a that a private upstream change reports was confirmed independently (0x102cce4). 21 of 21 '
                       'experimental checks: nine added films, explicit and AS SHOT, pixel-identical to the camera\'s shots',
        existing_tests=TESTS,
        approach='D',
        approach_reason='independent implementation from our own traces; a private upstream change (Ties) remains permission unknown and was not '
                        'used; verified only in the experimental emulator (the approved emulator refuses the screen)',
        integration_status='M65: implemented (nine added films, AS SHOT), experimental emulator verified '
                           '(X100T_M65_RAW_CONVERSION.md)',
        remaining_work='approved-emulator exercise (refused screen, M62); card films and hidden Neutral not offered; '
                       'physical verification (NO-GO)'),
    'INV-24': dict(
        x100t_evidence='SAVE CURRENT SETTINGS, DUPLICATE, DELETE, favorites, C1-C7 (M50-M57); M64: UPDATE RECIPE (file and name '
                       'kept, verified backup and replace; X100T_M64_RECIPE_UPDATE.md); M65: 1-8 injected replace-write CRC '
                       'faults retried by stock and the update verified; 9 or more reach an emulator boundary '
                       '(X100T_M65_RECIPE_RECOVERY.md)',
        existing_tests=TESTS,
        integration_status='retained; M65: UPDATE RECIPE write-fault injection (X100T_M65_RECIPE_RECOVERY.md)',
        remaining_work='UPDATE RECIPE -47/-48/-49 recovery not exercised (emulator boundary); physical verification (NO-GO)'),
    'INV-34': dict(
        x100t_evidence='M64: GRID 9, GRID 24 and HD FRAMING selected and stored natively (experimental); M65: stored at '
                       '0xc97bb1 (set 0), applied with event 0x50, never read in live view (X100T_M65_FRAMING.md)',
        existing_tests=TESTS,
        approach_reason='experimental stock menus driven natively (P12, M62); M63: the mod loads there and its native menus '
                        'draw; M64: stock grids selected and stored there, overlay not observed; M65: no live-view reader of '
                        'the stored choice, so the overlay contract is not established; golden ratio not implemented',
        remaining_work='find the consumer of event 0x50 and the overlay plane; GOLDEN RATIO only after that '
                       '(X100T_M65_FRAMING.md)'),
}


def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    inventory = {i + 1: r for i, r in enumerate(json.loads(INVENTORY.read_text(encoding='utf-8'))['features'])}   # INV-n: entry n, as M64
    rows, changed = [], []
    for r in base['records']:
        r = dict(r)
        if r['id'] in UPDATES:
            r.update(UPDATES[r['id']])
            changed.append(r['id'])
        if r['id'].startswith('INV-'):
            r['local_status'] = inventory[int(r['id'][4:])]['status']
        rows.append(r)
    if sorted(changed) != sorted(UPDATES) or len(rows) != 78:
        raise SystemExit('ledger records differ from M64')
    OUT_JSON.write_text(json.dumps({'schema': 1, 'milestone': 'M65', 'date': '2026-12-06', 'base': BASE.relative_to(ROOT).as_posix(),
                                    'changed': changed, 'fields': m64.FIELDS, 'classifications': m64.CLASSES,
                                    'approaches': m64.APPROACHES, 'records': rows}, indent=1, ensure_ascii=False) + '\n',
                        encoding='utf-8')
    text = m64.markdown(rows).replace('# X100T upstream integration ledger (M64)', '# X100T upstream integration ledger (M65)')
    text = text.replace('`reports/m64_tools/integration_ledger.py`', '`reports/m65_tools/integration_ledger.py`')
    text = text.replace('`reports/m64-prov/integration_ledger.json`', '`reports/m65-prov/integration_ledger.json`')
    OUT_MD.write_text(text, encoding='utf-8')
    print(len(rows), 'records;', 'changed', changed)


if __name__ == '__main__':
    main()
