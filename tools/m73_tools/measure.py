# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: M72's run measurement (reports/m72_tools/measure.py) with the programmed gain table checked against the
independent half-step definition for every grid variant (0-3) and both tone blocks (keys 0-99, 100-199), and the
JPEG maker note (with development dynamic range). Read only.

    python reports/m73_tools/measure.py [--hl-row-was-shadow] OUT.json RUN_DIR [RUN_DIR ...]

--hl-row-was-shadow: for the monochrome film runs m73-q-f-mono*/sepia* (harness defect kept): COLOR is dimmed and skipped
for monochrome films, so m72.hl's row count landed on SHADOW TONE (screenshot s42 of m73-q-f-mono-hl+1.5). Their
named HIGHLIGHT value was set on SHADOW; the check uses that (requested_as_set), and the name is left unchanged."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m72_tools import measure as m72  # noqa: E402
from m72_tools.half_step import independent  # noqa: E402
from m73_tools import makernote  # noqa: E402,F401  (adds tag 0x1403)
from m72_tools.makernote import read as maker  # noqa: E402


def measure(run, shadow=False):
    res = m72.measure(run)
    hl, sh = res['requested']['hl'], res['requested']['sh']
    if shadow:
        hl, sh = 0.0, hl
        res['requested_as_set'] = dict(hl=hl, sh=sh, why='COLOR dimmed for monochrome: the HL row count reached SHADOW TONE')
    f = res['gain_fields']
    res['matches'] = [[b, v] for b in (0, 100) for v in range(4) if f and f == independent(m72.ROWS, hl, sh, v, b)]
    jpgs = sorted(Path(run).glob('save*/DSCF*.JPG'))
    res['maker'] = maker(jpgs[-1]) if jpgs else None
    return res


if __name__ == '__main__':
    args = sys.argv[1:]
    shadow = '--hl-row-was-shadow' in args
    args = [a for a in args if a != '--hl-row-was-shadow']
    out = [measure(r, shadow) for r in args[1:]]
    Path(args[0]).write_text(json.dumps(out, indent=1))
    print(len(out), 'runs measured;', sum(1 for r in out if r['matches']), 'gain tables equal the definition for some '
          'block and variant')
