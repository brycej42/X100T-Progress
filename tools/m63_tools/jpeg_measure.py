# SPDX-License-Identifier: GPL-2.0-or-later
"""M63: per-shot colour measurements of camera JPEGs (decoded with Pillow; read-only).

For each JPEG: dimensions; whole-frame mean R, G, B; R/G and B/G ratios; mean chroma (|R-G| + |B-G|)/2; mean of
the 8 vertical bands of the colour-bar scene. Usage: python reports/m63_tools/jpeg_measure.py OUT.json JPEG..."""
import json
import sys

import numpy as np
from PIL import Image


def measure(path):
    im = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64)
    h, w, _ = im.shape
    r, g, b = (im[..., k].mean() for k in range(3))
    chroma = (np.abs(im[..., 0] - im[..., 1]) + np.abs(im[..., 2] - im[..., 1])).mean() / 2
    bands = [[round(float(v), 2) for v in im[:, i * w // 8:(i + 1) * w // 8].reshape(-1, 3).mean(0)] for i in range(8)]
    return dict(file=path, width=w, height=h, mean=[round(r, 2), round(g, 2), round(b, 2)], r_over_g=round(r / g, 4),
                b_over_g=round(b / g, 4), chroma=round(float(chroma), 3), bands=bands)


def main():
    rows = [measure(p) for p in sys.argv[2:]]
    open(sys.argv[1], 'w').write(json.dumps(rows, indent=1))
    for r in rows:
        print(r['file'][-40:], r['width'], r['height'], r['mean'], 'R/G', r['r_over_g'], 'B/G', r['b_over_g'], 'chroma', r['chroma'])


if __name__ == '__main__':
    main()
