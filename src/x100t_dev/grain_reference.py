# SPDX-License-Identifier: GPL-2.0-or-later
"""NumPy port of Taylor Chapman's integer grain oracle, for whole-plane comparison with emulated ARM.

tools/film_grain/reference.py is exact but runs per pixel in Python. This port computes the same
integers block by block, and tests check it against the oracle row for row. Packed Y0 Y1 Cb Cr rows.
Local research only.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np

ORACLE = Path(__file__).resolve().parents[2] / 'adapted/taylor/grain/reference.py'
PAIRS = 64
BINS = 8


def oracle():
    spec = importlib.util.spec_from_file_location('x100t_grain_oracle', ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=None)
def tables(size, strength):
    o = oracle()
    tile = o.template_bins(size) // 2  # 64 pairs: both samples quantize to 8 bins.
    mixes = np.array([[[o.mix(a, b, BINS, w) for b in range(BINS)] for a in range(BINS)] for w in (0, 1)], dtype=np.uint8)
    delta = np.zeros((16, BINS), dtype=np.int16)
    for level in range(16):
        for noise in range(BINS):
            value = o.trunc((2 * noise + 1 - BINS) * 640 * 37, BINS * 256)
            product = value * strength * o.AMPLITUDE[level]
            magnitude = (abs(product) + 4096) >> 13
            delta[level, noise] = -magnitude if product < 0 else magnitude
    return tile, mixes, delta


def band_noise(tile, mixes, width, seed, band, offsets):
    """Rows 0..33 of one block row, with each block's left edge blended, as noise_row composes them."""
    out = np.empty((34, width), dtype=np.uint8)
    for block, start in enumerate(range(0, width, 32)):
        ox, oy = offsets(seed, block, band)
        n = min(32, width - start)
        out[:, start:start + n] = tile[oy:oy + 34, ox:ox + n]
        if block:
            px, py = offsets(seed, block - 1, band)
            for k in range(min(2, n)):
                out[:, start + k] = mixes[k, tile[py:py + 34, px + 32 + k], out[:, start + k]]
    return out


def apply(rows, width, strength, size, seed):
    """rows: uint8 (height, pitch). Returns a grained copy; bytes past width * 2 and chroma stay."""
    tile, mixes, delta = tables(size, strength)
    offsets = oracle().offsets
    height = rows.shape[0]
    out = rows.copy()
    previous = None
    for band in range(0, (height + 31) // 32):
        current = band_noise(tile, mixes, width, seed, band, offsets)
        first, last = band * 32, min(band * 32 + 32, height)
        noise = current[:last - first].copy()
        if band:
            for r in (0, 1):
                if r < last - first:
                    noise[r] = mixes[r, previous[32 + r], noise[r]]
        groups = rows[first:last, :width * 2].reshape(last - first, width // 2, 4)
        level = groups[:, :, 0] >> 4
        target = out[first:last, :width * 2].reshape(last - first, width // 2, 4)
        for sample in (0, 1):
            value = groups[:, :, sample].astype(np.int16) + delta[level, noise[:, sample::2]]
            target[:, :, sample] = np.clip(value, 0, 255).astype(np.uint8)
        previous = current
    return out
