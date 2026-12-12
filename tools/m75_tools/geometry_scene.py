# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: deterministic sensor-side geometry chart (X100T_M75_GEOMETRY_VALIDATION.md).

    python reports/m75_tools/geometry_scene.py OUT_DIR    # writes m75-geometry.bmp (2448 x 1632, 24-bit) + .json

Original, generated from fixed arithmetic; no third-party image. It enters the camera through
experimental/m63_loader/run.py --sensor-scene as radiance at the capture sensor before readout (M70). At 2448 x 1632
it fills the 4896 x 3264 frame at a uniform scale of 2.

Layout (scene pixels, origin top left):
* Position code: the 48-pixel left strip encodes the row (green = 255 * y / (H - 1), red = blue = 0); the 48-pixel top
  strip encodes the column (red = 255 * x / (W - 1)). A crop's first and last rows and columns are read from them.
* Grid: thin dark lines every 96 pixels, with every fourth line darker; a center cross (white with black edges).
* Corner markers: 160-pixel squares, top left red, top right green, bottom left blue, bottom right yellow. Each is
  inset by 48 so the position strips stay readable.
* Circles: concentric rings at the center (radii 80, 160, 240, 320) and one ring at each quadrant center (radius 120);
  stretching makes them elliptical.
* Bands: a cyan band in the upper 20 % and a magenta band in the lower 20 %, outside every crop that keeps the middle 60 %.
* Fine texture: a 1-pixel checkerboard square left of center and a 2-pixel one right of center.
* Color patches: 12 patches in a row just below the center.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

W, H = 2448, 1632
STRIP = 48


def scene():
    a = np.full((H, W, 3), 150, np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    # bands (drawn first; everything else overlays)
    a[STRIP:int(0.2 * H)] = (120, 190, 200)
    a[int(0.8 * H):] = (200, 120, 190)
    # grid
    for x in range(0, W, 96):
        a[:, x:x + 2] = 40 if (x // 96) % 4 == 0 else 90
    for y in range(0, H, 96):
        a[y:y + 2, :] = 40 if (y // 96) % 4 == 0 else 90
    cx, cy = W // 2, H // 2
    # circles
    r = np.hypot(xx - cx, yy - cy)
    for radius in (80, 160, 240, 320):
        a[np.abs(r - radius) < 3] = (20, 20, 20)
    for qx, qy in ((W // 4, H // 4), (3 * W // 4, H // 4), (W // 4, 3 * H // 4), (3 * W // 4, 3 * H // 4)):
        a[np.abs(np.hypot(xx - qx, yy - qy) - 120) < 3] = (240, 240, 240)
    # fine texture
    t = 160
    a[cy - t // 2:cy + t // 2, cx - 560:cx - 560 + t] = np.where(((xx + yy) % 2 == 0)[:t, :t, None], 230, 30)
    a[cy - t // 2:cy + t // 2, cx + 400:cx + 400 + t] = np.where((((xx // 2) + (yy // 2)) % 2 == 0)[:t, :t, None], 230, 30)
    # color patches
    patches = [(200, 40, 40), (40, 160, 60), (40, 60, 190), (40, 170, 190), (180, 50, 160), (225, 200, 40),
               (225, 120, 30), (110, 60, 150), (52, 52, 52), (118, 118, 118), (200, 200, 200), (226, 180, 150)]
    for i, rgb in enumerate(patches):
        x0 = cx - 6 * 64 + i * 64
        a[cy + 360:cy + 420, x0:x0 + 60] = rgb
    # center cross
    a[cy - 3:cy + 3, cx - 200:cx + 200] = 0
    a[cy - 200:cy + 200, cx - 3:cx + 3] = 0
    a[cy - 1:cy + 1, cx - 200:cx + 200] = 255
    a[cy - 200:cy + 200, cx - 1:cx + 1] = 255
    # corners
    m, s = STRIP, 160
    a[m:m + s, m:m + s] = (230, 30, 30)
    a[m:m + s, W - m - s:W - m] = (30, 200, 30)
    a[H - m - s:H - m, m:m + s] = (30, 30, 230)
    a[H - m - s:H - m, W - m - s:W - m] = (230, 220, 30)
    # position strips (last: always readable)
    a[:, :STRIP] = 0
    a[:, :STRIP, 1] = np.rint(255 * np.arange(H) / (H - 1)).astype(np.uint8)[:, None]
    a[:STRIP, STRIP:] = 0
    a[:STRIP, STRIP:, 0] = np.rint(255 * np.arange(STRIP, W) / (W - 1)).astype(np.uint8)[None, :]
    return a


def bmp(rgb):
    h, w, _ = rgb.shape
    row = (w * 3 + 3) & ~3
    pixels = bytearray()
    for y in range(h - 1, -1, -1):
        line = rgb[y, :, ::-1].tobytes()
        pixels += line + bytes(row - len(line))
    header = b'BM' + (54 + len(pixels)).to_bytes(4, 'little') + bytes(4) + (54).to_bytes(4, 'little')
    info = (40).to_bytes(4, 'little') + w.to_bytes(4, 'little') + h.to_bytes(4, 'little') + (1).to_bytes(2, 'little') + \
        (24).to_bytes(2, 'little') + bytes(4) + len(pixels).to_bytes(4, 'little') + (2835).to_bytes(4, 'little') * 2 + bytes(8)
    return header + info + bytes(pixels)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    data = bmp(scene())
    (out / 'm75-geometry.bmp').write_bytes(data)
    meta = dict(name='m75-geometry', width=W, height=H, strip=STRIP, sha256=hashlib.sha256(data).hexdigest(),
                sensor_scale=4896 / W, layout=__doc__.split('Layout')[1].strip())
    (out / 'm75-geometry.json').write_text(json.dumps(meta, indent=1))
    print(meta['sha256'], len(data))


if __name__ == '__main__':
    main(sys.argv[1])
