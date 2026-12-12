# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: JPEG quality in the crop (runs m75-q-MODE-3x2 / -6524, plan-size5). Read only.
    python reports/m75_tools/quality_check.py QUAL_DIR OUT.json
Per run: each JPEG's quantization tables (DQT, by table id), byte size, encoded size and Exif claim, the 65:24 frame
against the centre band of its 3:2 twin, and for RAW runs the RAF CFA payload's SHA-256."""
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m75_tools.image_geometry import describe, inconsistent, segments  # noqa: E402


def dqt(j):
    out = {}
    for m, o, n in segments(j):
        if m == 0xDB:
            seg, i = j[o + 4:o + 2 + n], 0
            while i < len(seg):
                pq, tq = seg[i] >> 4, seg[i] & 15
                size = 128 if pq else 64
                out[tq] = hashlib.sha256(seg[i + 1:i + 1 + size]).hexdigest()[:16]
                i += 1 + size
    return out


def cfa(path):
    b = path.read_bytes()
    co, cl = struct.unpack('>2I', b[100:108])
    return hashlib.sha256(b[co:co + cl]).hexdigest()


def main():
    qual, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = {}
    for mode in ('normal', 'ultra', 'ultraraw', 'raw'):
        pair = {}
        for tag in ('3x2', '6524'):
            run = qual / f'm75-q-{mode}-{tag}'
            jpg = sorted(run.glob('save*/*.JPG'))
            raf = sorted(run.glob('save*/*.RAF'))
            r = dict(files=sorted(p.name for p in run.glob('save*/*')))
            if jpg:
                j = jpg[-1].read_bytes()
                r.update(bytes=len(j), dqt=dqt(j), images=describe(jpg[-1])['images'], consistent=not inconsistent(describe(jpg[-1])))
            if raf:
                r.update(cfa=cfa(raf[-1]), raf_images=describe(raf[-1])['images'], raf_consistent=not inconsistent(describe(raf[-1])))
            pair[tag] = r
        a, b = pair['3x2'], pair['6524']
        if 'dqt' in a and 'dqt' in b:
            pa = np.asarray(Image.open(sorted((qual / f'm75-q-{mode}-3x2').glob('save*/*.JPG'))[-1])).astype(np.int16)
            pb = np.asarray(Image.open(sorted((qual / f'm75-q-{mode}-6524').glob('save*/*.JPG'))[-1])).astype(np.int16)
            top = (pa.shape[0] - pb.shape[0]) // 2
            pair['same_tables'] = a['dqt'] == b['dqt']
            pair['band_mean'] = round(float(np.abs(pa[top:top + pb.shape[0]] - pb).mean()), 4)
            pair['band_max'] = int(np.abs(pa[top:top + pb.shape[0]] - pb).max())
        if 'cfa' in a and 'cfa' in b:
            pair['same_cfa'] = a['cfa'] == b['cfa']
        rows[mode] = pair
    out.write_text(json.dumps(rows, indent=1))
    for mode, pair in rows.items():
        print(mode, {k: v for k, v in pair.items() if k not in ('3x2', '6524')},
              {t: (pair[t].get('files'), pair[t].get('bytes'), pair[t].get('consistent'), pair[t].get('raf_consistent'))
               for t in ('3x2', '6524')})


if __name__ == '__main__':
    main()
