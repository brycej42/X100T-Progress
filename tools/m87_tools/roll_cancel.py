# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 8 (X100T_M87_FILM_ROLL.md): CANCEL ROLL puts the film and effects back. The photo after CANCEL in m87-roll-custom against the
bracket study's references: a camera with the same settings before the roll. The bracket shot during the locked roll against C1, C2, C3
in the same order (grain is seeded by the shot, so the order matters)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import PROV  # noqa: E402  (installs the write guard)
from m87_tools.bracket_runs import RUNS  # noqa: E402


def main():
    from PIL import Image, ImageChops
    mine = [Image.open(p).convert('RGB') for p in sorted((RUNS / 'm87-roll-custom').glob('DSCF*.JPG'))]
    out = {}
    for i, name in ((0, 'allref/DSCF0001'), (1, 'allref/DSCF0002'), (2, 'allref/DSCF0003'), (3, 'liveref/DSCF0001')):
        other = Image.open(RUNS / f'm87-cb-{name}.JPG').convert('RGB')
        out[f'photo {i + 1} / {name}'] = max(high for _, high in ImageChops.difference(mine[i], other).getextrema()) if mine[i].size == other.size else None
    (PROV / 'roll').mkdir(exist_ok=True)
    (PROV / 'roll/cancel.json').write_bytes((json.dumps(out, indent=1) + '\n').encode())
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
