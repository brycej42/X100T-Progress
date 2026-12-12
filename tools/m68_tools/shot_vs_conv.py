# SPDX-License-Identifier: GPL-2.0-or-later
"""M68 Track A: a conversion's JPEG (m68-c-E, DSCF0002) against the same effect applied at capture (m68-s-E,
DSCF0001), and the source RAFs of the conversion runs against each other (the camera never rewrites a RAF).

    python reports/m68_tools/shot_vs_conv.py QUAL_DIR OUT.json"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def img(p):
    return np.asarray(Image.open(p).convert('RGB'), np.int16)


def main(qual, out):
    qual = Path(qual)
    res = {}
    for s in sorted(qual.glob('m68-s-*')):
        if not s.is_dir():
            continue
        name = s.name[len('m68-s-'):]
        c = qual / f'm68-c-{name}'
        sj = sorted(s.glob('save*/DSCF0001.JPG'))
        cj = sorted(c.glob('save*/DSCF0002.JPG'))
        if not sj or not cj:
            res[name] = dict(missing=True)
            continue
        a, b = img(sj[-1]), img(cj[-1])
        d = np.abs(a - b)
        res[name] = dict(shot=list(a.shape[1::-1]), conversion=list(b.shape[1::-1]),
                         max_abs=int(d.max()), mean_abs=round(float(d.mean()), 4),
                         over2=round(float((d.max(axis=2) > 2).mean()), 6),
                         shot_mean=[round(float(v), 2) for v in a.reshape(-1, 3).mean(0)],
                         conv_mean=[round(float(v), 2) for v in b.reshape(-1, 3).mean(0)])
    rafs = {}
    for c in sorted(qual.glob('m68-c-*')):
        r = sorted(c.glob('save*/DSCF0001.RAF'))
        if r:
            rafs[c.name] = hashlib.sha256(r[-1].read_bytes()).hexdigest()
    res['raf_sha256'] = rafs
    Path(out).write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        if k != 'raf_sha256':
            print(k, v)
    print('distinct RAFs', len(set(rafs.values())), 'of', len(rafs))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
