# SPDX-License-Identifier: GPL-2.0-or-later
"""M44 reference chart for still-pass effects, written into the developed Y0 Y1 Cb Cr plane before the begin seam (the
same host route as --lamps). Deterministic: the same plane bytes every run, whatever the camera developed, except the
row padding, which is kept from the camera's plane. Values are JFIF full-range YCbCr, the representation the encoder
receives (validated by decoding the JPEG: X100T_M44_IMAGE_QUALITY.md).

It replaces the developed image, so it evaluates plane effects (grain, halation, Color Chrome); it says nothing about
film simulations, which run before the plane exists.

Bands (rows of the 3264-row plane):
  0-543      16 gray steps, Y 0..255
  544-1087   smooth luma ramp left to right, Y 0..255
  1088-1631  18 color patches: saturated primaries and secondaries, half-saturation versions, neutrals, skin tones,
             sky, foliage
  1632-2175  luma gratings on mid gray, periods 2, 4, 8, 16, 32 and 64 pixels, then a checkerboard
  2176-3263  left half dark ground (Y 20), right half mid gray (Y 128): clipped discs of radius 8 to 120 pixels, and a
             hard white/black edge in each half"""
import hashlib

import numpy as np

WIDTH, HEIGHT = 4896, 3264
BAND = 544


def ycbcr(r, g, b):
    y = 0.299 * r + 0.587 * g + 0.114 * b
    return (round(y), round(128 - 0.168736 * r - 0.331264 * g + 0.5 * b), round(128 + 0.5 * r - 0.418688 * g - 0.081312 * b))


PATCHES = [
    ('red', (230, 30, 30)), ('green', (30, 200, 40)), ('blue', (30, 50, 220)), ('cyan', (30, 200, 220)),
    ('magenta', (210, 40, 200)), ('yellow', (240, 220, 30)),
    ('red half', (180, 110, 110)), ('green half', (110, 160, 110)), ('blue half', (110, 120, 180)),
    ('neutral 20', (51, 51, 51)), ('neutral 50', (128, 128, 128)), ('neutral 80', (204, 204, 204)),
    ('skin light', (230, 190, 160)), ('skin medium', (190, 140, 105)), ('skin dark', (110, 75, 55)),
    ('sky', (110, 160, 220)), ('foliage', (70, 110, 50)), ('orange', (240, 140, 40)),
]


def chart():
    """(Y, Cb, Cr) planes at full resolution; chroma is sampled per pixel pair from the left pixel."""
    y = np.zeros((HEIGHT, WIDTH), np.float64)
    cb = np.full((HEIGHT, WIDTH), 128.0)
    cr = np.full((HEIGHT, WIDTH), 128.0)
    x = np.arange(WIDTH)
    y[0:BAND] = np.minimum(255, (x * 16 // WIDTH) * 17)[None, :]
    y[BAND:2 * BAND] = np.round(x * 255 / (WIDTH - 1))[None, :]
    width = WIDTH // len(PATCHES)
    for k, (_, rgb) in enumerate(PATCHES):
        py, pcb, pcr = ycbcr(*rgb)
        sl = slice(k * width, (k + 1) * width if k < len(PATCHES) - 1 else WIDTH)
        y[2 * BAND:3 * BAND, sl], cb[2 * BAND:3 * BAND, sl], cr[2 * BAND:3 * BAND, sl] = py, pcb, pcr
    width = WIDTH // 7
    for k, period in enumerate((2, 4, 8, 16, 32, 64)):
        cols = x[k * width:(k + 1) * width]
        y[3 * BAND:4 * BAND, k * width:(k + 1) * width] = (128 + 80 * np.cos(2 * np.pi * cols / period))[None, :]
    rows = np.arange(3 * BAND, 4 * BAND)
    cols = x[6 * width:]
    y[3 * BAND:4 * BAND, 6 * width:] = np.where(((rows[:, None] // 8) + (cols[None, :] // 8)) % 2, 208, 48)
    half = WIDTH // 2
    y[4 * BAND:, :half], y[4 * BAND:, half:] = 20, 128
    bottom = y[4 * BAND:]                       # a view: rows 2176-3263
    yy, xx = np.mgrid[4 * BAND:HEIGHT, 0:WIDTH]
    for offset in (0, half):
        for cx, cy, radius in ((300, 2450, 8), (650, 2450, 24), (1100, 2450, 60), (1800, 2550, 120)):
            bottom[(yy - cy) ** 2 + (xx - offset - cx) ** 2 < radius ** 2] = 255
        # A hard vertical edge, white then black, in rows 2900-3263 of this half.
        y[2900:HEIGHT, offset + 300:offset + 1200] = 255
        y[2900:HEIGHT, offset + 1200:offset + 2100] = 0
    return np.clip(np.round(y), 0, 255).astype(np.uint8), np.clip(np.round(cb), 0, 255).astype(np.uint8), \
        np.clip(np.round(cr), 0, 255).astype(np.uint8)


def pack(plane_rows, pitch):
    """Write the chart into a copy of the camera's plane rows (HEIGHT x pitch bytes), keeping the row padding."""
    y, cb, cr = chart()
    rows = np.frombuffer(plane_rows, np.uint8).reshape(HEIGHT, pitch).copy()
    packed = rows[:, :WIDTH * 2].reshape(HEIGHT, WIDTH // 2, 4)
    packed[:, :, 0], packed[:, :, 1] = y[:, 0::2], y[:, 1::2]
    packed[:, :, 2], packed[:, :, 3] = cb[:, 0::2], cr[:, 0::2]
    return rows.tobytes()


def digest():
    """SHA-256 of the chart's pixel content (padding excluded)."""
    y, cb, cr = chart()
    return hashlib.sha256(y.tobytes() + cb[:, 0::2].tobytes() + cr[:, 0::2].tobytes()).hexdigest()


def film_scene(width=720, height=480, scale=1.0):
    """M45: a camera-side reference scene for the emulated sensor (power_cycle.start_board), entering before the film
    simulation, unlike chart(). Rows: 12 gray steps; a gray ramp; the 18 PATCHES colors; luma gratings (periods 2, 4,
    8 and 16 scene pixels) and a checkerboard; bright discs on dark and mid-gray ground. scale dims everything, as
    the existing twelve-patch scene does for the fixed metering. Returns a PIL RGB image."""
    from PIL import Image
    rgb = np.zeros((height, width, 3), np.float64)
    band = height // 5
    x = np.arange(width)
    rgb[0:band] = np.minimum(255, (x * 12 // width) * 23)[None, :, None]
    rgb[band:2 * band] = (x * 255 / (width - 1))[None, :, None]
    pw = width // len(PATCHES)
    for k, (_, color) in enumerate(PATCHES):
        rgb[2 * band:3 * band, k * pw:(k + 1) * pw if k < len(PATCHES) - 1 else width] = color
    gw = width // 5
    for k, period in enumerate((2, 4, 8, 16)):
        cols = x[k * gw:(k + 1) * gw]
        rgb[3 * band:4 * band, k * gw:(k + 1) * gw] = (128 + 80 * np.cos(2 * np.pi * cols / period))[None, :, None]
    rows = np.arange(3 * band, 4 * band)
    rgb[3 * band:4 * band, 4 * gw:] = np.where(((rows[:, None] // 4) + (x[None, 4 * gw:] // 4)) % 2, 208, 48)[..., None]
    rgb[4 * band:, :width // 2], rgb[4 * band:, width // 2:] = 20, 128
    yy, xx = np.mgrid[4 * band:height, 0:width]
    bottom = rgb[4 * band:]
    for offset in (0, width // 2):
        for cx, radius in ((60, 4), (150, 10), (260, 22)):
            bottom[(yy - (4 * band + band // 2)) ** 2 + (xx - offset - cx) ** 2 < radius ** 2] = 255
    return Image.fromarray(np.clip(np.round(rgb * scale), 0, 255).astype(np.uint8), 'RGB')
