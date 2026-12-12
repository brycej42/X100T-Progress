# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 MONOCHROMATIC COLOR availability checks (X100T_M65_MONOCHROMATIC_AVAILABILITY.md) over runs.py stage avail.

Per probe (runs.probe): the cursor from DATE STAMP after two DOWNs is 2, 3, 0 where the row is available (monochrome
films 7-10 and 20-23) and 2, 0, 1 where stock's row state skips it (every color film and SEPIA). Each probe's film is
the one the run set (run.json states, fsim). The row-state report (x100t_fx_mono_rows words 6-7) names the last film
asked and counts disabled answers; the values 18-19 (+5, -3 set on ACROS) are kept across color films and tone the
MONOCHROME shot (its gray patches: red above green, green equal to blue).

    python reports/m65_tools/avail_check.py OUT.json"""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
EXPECTED = {'m65-c-avail-a': [0, 20, 0, 5, 7],
            'm65-c-avail-b': [21, 22, 23, 8, 9, 10, 3, 1, 13, 12, 11, 14, 15, 16, 17, 18]}
AVAILABLE, DIMMED = [2, 3, 0], [2, 0, 1]


def mono(film):
    return 7 <= film <= 10 or 20 <= film <= 23


def words(hexbytes):
    b = bytes.fromhex(hexbytes)
    return list(struct.unpack(f'<{len(b) // 4}I', b))


def main():
    out, checks = Path(sys.argv[1]), []
    for name, films in EXPECTED.items():
        run = json.loads((RUNS / name / 'run.json').read_text())
        cursors = [run['cursors'][i:i + 3] for i in range(0, len(run['cursors']), 3)]
        states = [s['fsim'] for s in run['states']]
        checks.append(dict(run=name, check='no failure', ok=run['failure'] is None, value=run['failure']))
        checks.append(dict(run=name, check='probe count', ok=len(cursors) == len(films), value=len(cursors)))
        # the first probe follows the drive's own keys (film set by keys()), the others each follow a STATE
        checks.append(dict(run=name, check='films set', ok=states == films[1:], value=states))
        for film, cursor in zip(films, cursors):
            want = AVAILABLE if mono(film) else DIMMED
            checks.append(dict(run=name, check=f'film {film} row {"available" if mono(film) else "dimmed"}',
                               ok=cursor == want, value=cursor))
        rows = words(run['peek']['0x5f1780'])
        checks.append(dict(run=name, check='row-state report: last film asked', ok=rows[6] == films[-1], value=rows[6]))
        checks.append(dict(run=name, check='row-state report: disabled answers', ok=rows[7] > 0, value=rows[7]))
        if name == 'm65-c-avail-a':
            patches = run['patches'][0]
            gray = patches[:4]
            toned = all(r > g + 5 and abs(g - b) < 1.0 for r, g, b in gray)
            checks.append(dict(run=name, check='MONOCHROME shot toned by the kept +5 -3', ok=toned, value=gray))
            checks.append(dict(run=name, check='one shot', ok=len(run['photos']) == 1, value=len(run['photos'])))
    passed = sum(c['ok'] for c in checks)
    out.write_text(json.dumps(dict(passed=passed, total=len(checks), checks=checks), indent=1) + '\n')
    print(passed, 'of', len(checks))
    for c in checks:
        if not c['ok']:
            print('FAIL', c)


if __name__ == '__main__':
    main()
