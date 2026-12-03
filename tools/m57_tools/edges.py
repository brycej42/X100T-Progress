# SPDX-License-Identifier: GPL-2.0-or-later
"""Rendered value extents on DATE STAMP page panels (720 x 480): per row band, the first and last text column right of
x 480 (grey or white pixels; the blue arrow excluded). Usage: python reports/m57_tools/edges.py RUN..."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RUNS = Path(__file__).resolve().parents[1] / 'custom-run'
BANDS = (145, 193, 241, 289)


def extents(png):
    a = np.asarray(Image.open(png).convert('RGB')).astype(int)
    out = []
    for y0 in BANDS:
        band = a[y0 + 8:y0 + 40, 480:720]
        text = (band.min(2) > 110) & (np.abs(band[..., 0] - band[..., 2]) < 40)
        cols = np.where(text.any(0))[0]
        out.append((int(cols.min()) + 480, int(cols.max()) + 480) if len(cols) else None)
    return out


if __name__ == '__main__':
    for run in sys.argv[1:]:
        for p in sorted((RUNS / run).glob('*.png')):
            print(run, p.name, extents(p))
