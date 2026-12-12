# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 capacity-build checks (X100T_M65_NATIVE_MENU_ARCHITECTURE.md) over runs.py stages diag and diag-b: the
development-only build (X100T_DIAGNOSTIC_CAPACITY) registers thirteen page groups (eight stock-free groups of M46-M64
and the five spare ones), lists 21 row icons, and stores NEGATIVE (setting 0x43f, value 17) and MONOCHROMATIC COLOR
(0x45e-0x45f, values 18-19) past 0x40f; the kept card restores them on a cold boot. Panels are the SHOW captures.

    python reports/m65_tools/diag_check.py OUT.json"""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
GROUPS = [0x2e, 0x2f, 0x29, 0x28, 0x1a, 0x19, 0x18, 0x1d, 0x2c, 0x15, 0x0d, 0x0a, 0x1c]
VALUES = [1, 5, 12]           # NEGATIVE ON; WARM-COOL +5, MAGENTA-GREEN -3 (stored 12, as M64)
ICONS = 21
PANELS = {'m65-a-diag': 15, 'm65-a-diag-b': 1}


def words(hexbytes):
    b = bytes.fromhex(hexbytes)
    return list(struct.unpack(f'<{len(b) // 4}I', b))


def main():
    out, checks = Path(sys.argv[1]), []
    for name in ('m65-a-diag', 'm65-a-diag-b'):
        run = json.loads((RUNS / name / 'run.json').read_text())

        def check(what, ok, value):
            checks.append(dict(run=name, check=what, ok=bool(ok), value=value))
        check('no failure', run['failure'] is None, run['failure'])
        pages = words(run['peek']['0x5f1500'])
        check('page groups', pages[:16] == GROUPS + [0, 0, 0], [hex(g) for g in pages[:16]])
        check('page titles', all(pages[16:16 + 13]) and not any(pages[29:32]), [hex(t) for t in pages[16:32]])
        icons = words(run['peek']['0x5f1580'])
        listed = next((i for i in range(64) if icons[2 * i] == 0), 64)
        check('row icons listed', listed == ICONS, listed)
        values = words(run['peek']['0x5f2c00'])[17:20]
        check('values 17-19 (settings 0x43f, 0x45e, 0x45f)', values == VALUES, values)
        rows = words(run['peek']['0x5f1780'])
        check('MONOCHROMATIC COLOR rows: no dimming on ACROS', rows[6] == 20 and rows[7] == 0, rows[6:8])
        # diag-b boots diag's kept card: its first photo is diag's own shot (same SHA-256); one new shot is added
        kept = [] if name == 'm65-a-diag' else [p['sha256'] for p in json.loads((RUNS / 'm65-a-diag/run.json').read_text())['photos']]
        shas = [p['sha256'] for p in run['photos']]
        check('one shot', len(shas) == len(kept) + 1 and shas[:len(kept)] == kept, [p['bytes'] for p in run['photos']])
        panels = sorted(p.name for p in (RUNS / name).glob('drive-*-panel.png'))
        check('panels', len(panels) == PANELS[name], len(panels))
        if name == 'm65-a-diag-b':
            check('settings loaded from the kept card', run['loaded']['load_status'] == 0 and run['loaded']['loads'] == 1,
                  [run['loaded']['load_status'], run['loaded']['loads']])
    passed = sum(c['ok'] for c in checks)
    out.write_text(json.dumps(dict(passed=passed, total=len(checks), checks=checks), indent=1) + '\n')
    print(passed, 'of', len(checks))
    for c in checks:
        if not c['ok']:
            print('FAIL', c)


if __name__ == '__main__':
    main()
