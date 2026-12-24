# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track A (X100T_M81_NATIVE_RESIZE.md): each native RESIZE output against its source, read only. The source JPEG
(DSCF0001) is scaled on the host to the output's size (PIL, LANCZOS); the output (DSCF0002) must decode whole, have the
expected size, and match the scaled source (PSNR, mean absolute difference per channel). Also the Exif pixel size.

    python reports/m81_tools/resize_measure.py OUT.json RUN [RUN ...]"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'


def exif_size(img):
    e = img.getexif().get_ifd(0x8769)
    return e.get(0xa002), e.get(0xa003)


def measure(run):
    d = RUNS / run
    src, out = d / 'DSCF0001.JPG', d / 'DSCF0002.JPG'
    row = dict(run=run, source=None, output=None)
    if not out.exists():
        row['output'] = 'missing'
        return row
    a, b = Image.open(src), Image.open(out)
    b.load()
    row.update(source=a.size, output=b.size, exif=exif_size(b), source_exif=exif_size(a),
               output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(), output_bytes=out.stat().st_size)
    ref = np.asarray(a.convert('RGB').resize(b.size, Image.LANCZOS), dtype=np.float64)
    got = np.asarray(b.convert('RGB'), dtype=np.float64)
    mse = float(((ref - got) ** 2).mean())
    row.update(psnr=round(10 * np.log10(255 ** 2 / mse), 2) if mse else None,
               mad=[round(float(abs(ref[..., c] - got[..., c]).mean()), 3) for c in range(3)])
    row.update(coarse(a, b))
    return row


def coarse(a, b, width=432):
    """Both images at 1/8 of the output (box filter): PSNR and the integer shift (output against source, within 3
    coarse pixels = 24 output pixels) that minimizes the difference. A geometry error shows as a shift or a low PSNR."""
    size = (width, round(width * b.size[1] / b.size[0]))
    ref = np.asarray(a.convert('L').resize(size, Image.BOX), dtype=np.float64)
    got = np.asarray(b.convert('L').resize(size, Image.BOX), dtype=np.float64)
    best = None
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r = ref[3 + dy:size[1] - 3 + dy, 3 + dx:size[0] - 3 + dx]
            g = got[3:size[1] - 3, 3:size[0] - 3]
            m = float(((r - g) ** 2).mean())
            if best is None or m < best[0]:
                best = (m, dx, dy)
    return dict(coarse_psnr=round(10 * np.log10(255 ** 2 / best[0]), 2) if best[0] else None, coarse_shift=best[1:])


if __name__ == '__main__':
    rows = [measure(r) for r in sys.argv[2:]]
    Path(sys.argv[1]).write_text(json.dumps(rows, indent=1) + '\n')
    for r in rows:
        print(json.dumps(r))
