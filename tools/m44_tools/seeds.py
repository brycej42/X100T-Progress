# SPDX-License-Identifier: GPL-2.0-or-later
"""M44: grain seeds within one session. Reads the two-shot runs (m44-grain-two-shots-mode0/1): each shot's seed from
the pass state and whether the two JPEGs' pixels differ. Read only. Writes reports/m44-prov/seeds.json.

Usage: python reports/m44_tools/seeds.py"""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'


def main():
    out = {}
    for mode in (0, 1):
        d = RUNS / f'm44-grain-two-shots-mode{mode}'
        j = json.loads((d / 'run.json').read_text())
        jpegs = sorted(d.glob('*.JPG'))
        pixels = [hashlib.sha256(np.asarray(Image.open(p).convert('RGB')).tobytes()).hexdigest() for p in jpegs]
        out[str(mode)] = dict(run=d.name, jpegs=[p.name for p in jpegs], seeds=[(s.get('state') or {}).get('last_seed') for s in j['shots']],
                              identical_pixels=len(set(pixels)) < len(pixels), pixel_sha256=pixels)
    (DEV / 'reports/m44-prov/seeds.json').write_text(json.dumps(out, indent=1))
    print(json.dumps({k: (v['seeds'], v['identical_pixels']) for k, v in out.items()}))


if __name__ == '__main__':
    main()
