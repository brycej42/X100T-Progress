# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 15 (X100T_M87_GRAIN.md), HOST ONLY: could LARGE be coarser with the 64 x 64 template the image already has?

The template is Gaussian noise under a symmetric 3 x 3 kernel (adapted/taylor/grain/grain.c). Each candidate keeps that store and
changes only how the template is filled: the kernel's weights, or the same kernel run a second time over the wrapped template.
Measured on the template and on a 1024 x 1024 plane laid as grain.c lays it (32-pixel blocks from random windows, two-pixel
overlaps with its 222/128 weights): correlation at lags 1 to 4 and 6, the largest correlation at lags 5 to 200 (repeats), and
the eight-direction spread. Yardsticks from a private upstream change (film-grain/README.md, X100VI law): LARGE lag 1 0.76.

    python reports/m87_tools/grain_study.py    (-> reports/m87-prov/grain/study.json, sheet.png)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import PROV  # noqa: E402  (installs the write guard)

N, B = 64, 32
KERNELS = {'SMALL (menu)': [(8, 2, 1)], 'LARGE (menu)': [(4, 2, 1)], 'wide 3x3': [(2, 2, 1)], 'LARGE twice': [(4, 2, 1)] * 2,
           'wide twice': [(2, 2, 1)] * 2, 'wide three times': [(2, 2, 1)] * 3}


def template(kernels, seed=120):
    t = np.random.default_rng(seed).normal(size=(N, N))
    for c, a, d in kernels:
        roll = lambda y, x: np.roll(t, (y, x), (0, 1))
        t = c * t + a * (roll(0, 1) + roll(0, -1) + roll(1, 0) + roll(-1, 0)) + d * (roll(1, 1) + roll(1, -1) + roll(-1, 1) + roll(-1, -1))
    t = (t - t.mean()) / t.std()
    return (np.clip(np.floor((t + 3) * 16 / 6), 0, 15) + .5) * 6 / 16 - 3             # the image's 16 levels


def plane(t, size=1024, seed=7):
    rng, out = np.random.default_rng(seed), np.zeros((size, size))
    w = np.array([222, 128]) / 256
    starts = rng.integers(0, N // 2, (size // B + 1, size // B + 1, 2)) * 2
    tile = np.tile(t, (3, 3))
    for by in range(size // B):
        for bx in range(size // B):
            y0, x0 = starts[by, bx]
            block = tile[y0:y0 + B + 2, x0:x0 + B + 2]
            here = out[by * B:by * B + B + 2, bx * B:bx * B + B + 2]
            mix = block[:here.shape[0], :here.shape[1]].copy()
            if by:
                mix[:2] = here[:2] * w[:, None] + mix[:2] * w[::-1, None]
            if bx:
                mix[:, :2] = here[:, :2] * w[None] + mix[:, :2] * w[None, ::-1]
            here[:] = mix
    return out


def correlation(p):
    f = np.fft.fft2(p - p.mean())
    c = np.fft.ifft2(np.abs(f) ** 2).real
    return c / c[0, 0]


def main():
    out, tiles = {}, []
    for name, kernels in KERNELS.items():
        rows = []
        for seed in range(120, 132):
            c = correlation(plane(template(kernels, seed), seed=seed))
            lag = lambda n: (c[0, n] + c[n, 0]) / 2
            ring = c[:201, :201].copy()
            ring[:5, :5] = 0
            rows.append([lag(1), lag(2), lag(3), lag(4), lag(6), ring.max(), abs(c[0, 1] - c[1, 0]), c[1, 1]])
        mean = np.mean(rows, axis=0)
        out[name] = dict(lags={k: round(float(v), 3) for k, v in zip((1, 2, 3, 4, 6), mean)}, repeat=round(float(np.max(np.array(rows)[:, 5])), 3),
                         row_column_difference=round(float(np.max(np.array(rows)[:, 6])), 3), diagonal=round(float(mean[7]), 3))
        p = plane(template(kernels))[:256, :256] * 14 + 128
        tiles.append(np.kron(np.clip(p, 0, 255), np.ones((2, 2))))
        print(name, out[name])
    Image.fromarray(np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])]).astype(np.uint8)).save(PROV / 'grain/sheet.png')
    (PROV / 'grain/study.json').write_bytes((json.dumps(out, indent=1) + '\n').encode())


if __name__ == '__main__':
    main()
