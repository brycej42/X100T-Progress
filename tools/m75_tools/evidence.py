# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: collect the recorded evidence the M75 tests read (reports/m75-prov/evidence.json) from the experimental
qualification directory. Read only on the photographs.

    python reports/m75_tools/evidence.py QUAL_DIR OUT.json

- runs: every m75-* run's shape report and per-image geometry (summarize.run_summary);
- crops: each added-ratio JPEG located in its size's stock 3:2 reference (m75-r-a-L3x2, -M3x2, -S3x2) by an exhaustive
  search of +-4 pixels around the centered position, with the mean and maximum pixel difference there;
- raf: for each RAW+JPEG run, the CFA payload's SHA-256 and whether it equals the stock-ratio twin's."""
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m75_tools.summarize import run_summary  # noqa: E402

REFERENCES = {'L': 'm75-r-a-L3x2', 'M': 'm75-r-a-M3x2', 'S': 'm75-r-a-S3x2'}
# runs whose last JPEG is an added ratio at the given size letter (plan-size2 native runs and plan-size5 reruns)
CROP_RUNS = {'m75-n2-L65x24': 'L', 'm75-n2-L4x3': 'L', 'm75-n2-L5x4': 'L', 'm75-n2-M65x24': 'M', 'm75-n2-M4x3': 'M',
             'm75-n2-S65x24': 'S', 'm75-n2-S5x4': 'S', 'm75-p-S43': 'S', 'm75-p-M54': 'M'}
RAW_RUNS = {'m75-p-raw-L6524': 'm75-p-raw-L32', 'm75-p-raw-L43': 'm75-p-raw-L32', 'm75-p-raw-L54': 'm75-p-raw-L32',
            'm75-p-raw-M54': 'm75-p-raw-L32', 'm75-p-raw-S6524': 'm75-p-raw-L32', 'm75-p-raw-S43': 'm75-p-raw-L32',
            'm75-c-raw-1': 'm75-c-raw-0', 'm75-p-raw-L32': 'm75-c-raw-a',
            'm75-q2-raw-6524': 'm75-q-raw-3x2', 'm75-q-raw-6524': 'm75-q-raw-3x2'}


def last_jpeg(run):
    return sorted(run.glob('save*/*.JPG'))[-1]


def locate(reference, image):
    a = np.asarray(Image.open(reference)).astype(np.int16)
    b = np.asarray(Image.open(image)).astype(np.int16)
    big_h, big_w = a.shape[:2]
    h, w = b.shape[:2]
    ct, cl = (big_h - h) // 2, (big_w - w) // 2
    best = None
    for t in range(max(0, ct - 4), min(big_h - h, ct + 4) + 1):
        for left in range(max(0, cl - 4), min(big_w - w, cl + 4) + 1):
            d = float(np.abs(a[t:t + h:4, left:left + w:4] - b[::4, ::4]).mean())
            if best is None or d < best[0]:
                best = (d, t, left)
    _, top, left = best
    diff = np.abs(a[top:top + h, left:left + w] - b)
    return dict(width=w, height=h, ratio=round(w / h, 4), top=top, left=left, centered_top=(big_h - h) / 2,
                centered_left=(big_w - w) / 2, mean=round(float(diff.mean()), 3), max=int(diff.max()),
                identical=bool((diff == 0).all()))


def cfa_sha(path):
    b = path.read_bytes()
    co, cl = struct.unpack('>2I', b[100:108])
    return hashlib.sha256(b[co:co + cl]).hexdigest()


def main():
    qual, out = Path(sys.argv[1]), Path(sys.argv[2])
    runs = {p.name: run_summary(p) for p in sorted(qual.iterdir())
            if p.is_dir() and p.name.startswith('m75-') and (p / 'report.json').exists()}
    crops = {}
    for name, letter in CROP_RUNS.items():
        if (qual / name).is_dir():
            crops[name] = locate(last_jpeg(qual / REFERENCES[letter]), last_jpeg(qual / name))
    raf = {}
    for name, twin in RAW_RUNS.items():
        a, b = qual / name / 'save0/DSCF0001.RAF', qual / twin / 'save0/DSCF0001.RAF'
        if a.exists() and b.exists():
            raf[name] = dict(twin=twin, cfa_sha256=cfa_sha(a), equal=cfa_sha(a) == cfa_sha(b))
    out.write_text(json.dumps(dict(runs=runs, crops=crops, raf=raf), indent=1))


if __name__ == '__main__':
    main()
