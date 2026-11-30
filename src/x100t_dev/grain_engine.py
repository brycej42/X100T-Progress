# SPDX-License-Identifier: GPL-2.0-or-later
"""Standalone film-grain model on packed Y0 Y1 Cb Cr planes. Integer arithmetic, deterministic.

An original design inspired by the X100VI controls, not a measured Fujifilm algorithm. The luminance
weighting and strengths are hypotheses until reference images are measured. Luma only: chroma and
the padding after each line are never written.
"""
from dataclasses import dataclass

import numpy as np

OFF, WEAK, STRONG = 'off', 'weak', 'strong'
SMALL, LARGE = 'small', 'large'
# Target standard deviation at full weight, in 1/16 of an 8-bit code. Hypothesis, not measured.
STRENGTH_Q4 = {WEAK: 32, STRONG: 64}
# Separable integer kernels. Binomial taps have no flat top, so there are no block edges.
KERNELS = {SMALL: (1, 2, 1), LARGE: (1, 4, 7, 9, 7, 4, 1)}
BAND_LINES = 128


def luminance_weights():
    """Q8 weight per luma code: a parabola with a floor. A hypothesis, not a Fujifilm curve."""
    codes = np.arange(256, dtype=np.int64)
    weight = 64 + (192 * 4 * codes * (255 - codes)) // (255 * 255)
    return weight.astype(np.int32)


WEIGHTS = luminance_weights()


def hashed(lines, width, seed):
    """Signed 8-bit white noise from a counter hash, so any band can be made independently."""
    y = lines.astype(np.uint32)[:, None]
    x = np.arange(width, dtype=np.uint32)[None, :]
    h = (y * np.uint32(0x9e3779b1)) ^ (x * np.uint32(0x85ebca77)) ^ np.uint32(seed & 0xffffffff)
    h ^= h >> np.uint32(16)
    h *= np.uint32(0x7feb352d)
    h ^= h >> np.uint32(15)
    h *= np.uint32(0x846ca68b)
    h ^= h >> np.uint32(16)
    return (h >> np.uint32(24)).astype(np.int32) - 128


def convolve(field, kernel, axis):
    half = len(kernel) // 2
    size = field.shape[axis]
    padded = np.pad(field, [(half, half) if a == axis else (0, 0) for a in range(field.ndim)], mode='wrap')
    out = np.zeros_like(field, dtype=np.int32)
    for offset, tap in enumerate(kernel):
        window = np.take(padded, np.arange(offset, offset + size), axis=axis)
        out += window * tap
    return out


def kernel_norm(size):
    """Q12 gain giving the filtered field the unit variance of a unit-variance input."""
    kernel = np.array(KERNELS[size], dtype=np.float64)
    white_std = 73.9  # Standard deviation of uniform signed 8-bit noise.
    gain = 1.0 / (white_std * float(np.sum(kernel ** 2)))
    return int(round(gain * 4096 * 4096))


NORM = {size: kernel_norm(size) for size in KERNELS}


def field(first, count, width, size, seed):
    """Unit-variance grain in Q8 for lines first..first+count, identical however bands are cut."""
    kernel = KERNELS[size]
    half = len(kernel) // 2
    lines = np.arange(first - half, first + count + half)
    raw = hashed(lines, width, seed)
    across = convolve(raw, kernel, 1)
    down = np.zeros((count, width), dtype=np.int64)
    for offset, tap in enumerate(kernel):
        down += across[offset:offset + count].astype(np.int64) * tap
    return ((down * NORM[size]) >> 16).astype(np.int32)


@dataclass(frozen=True)
class Setting:
    strength: str = OFF
    size: str = SMALL
    seed: int = 1


def apply_plane(plane, width, height, pitch, setting):
    """A new plane with grain on Y0 and Y1. plane holds height lines of pitch bytes."""
    out = np.array(plane, dtype=np.uint8, copy=True)
    if setting.strength == OFF:
        return out
    lines = out[:height * pitch].reshape(height, pitch)
    q4 = STRENGTH_Q4[setting.strength]
    for first in range(0, height, BAND_LINES):
        count = min(BAND_LINES, height - first)
        pixels = lines[first:first + count, :width * 2].reshape(count, width // 2, 4)
        luma = pixels[:, :, :2].reshape(count, width).astype(np.int32)
        grain = field(first, count, width, setting.size, setting.seed)
        delta = (grain * WEIGHTS[luma] * q4) >> 20
        pixels[:, :, :2] = np.clip(luma + delta, 0, 255).astype(np.uint8).reshape(count, width // 2, 2)
    return out


def luma(plane, width, height, pitch):
    lines = np.asarray(plane, dtype=np.uint8)[:height * pitch].reshape(height, pitch)
    return lines[:, :width * 2].reshape(height, width // 2, 4)[:, :, :2].reshape(height, width)


def autocorrelation(values, lag):
    a = values[:, :-lag].astype(np.float64).ravel()
    b = values[:, lag:].astype(np.float64).ravel()
    a -= a.mean()
    b -= b.mean()
    return float((a * b).mean() / (a.std() * b.std()))
