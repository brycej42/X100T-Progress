# SPDX-License-Identifier: GPL-2.0-or-later
"""M70: the deterministic sensor-side reference scene library (X100T_M70_PHOTOGRAPHIC_TEST_SUITE.md).

    python reports/m70_tools/scenes.py OUT_DIR      # writes every scene as a 720 x 480 24-bit sRGB BMP + scenes.json

Every scene is original, generated here from fixed arithmetic and fixed seeds (numpy PCG64); no third-party image is
used. They enter the camera through experimental/m63_loader/run.py --sensor-scene, i.e. as linear radiance at the EXR II
capture sensor before readout (X100T_M70_SENSOR_SCENE_VALIDATION.md). scenes.json records each scene's SHA-256, its
category (A-K of the M70 brief) and its region layout, which the measurement tools read.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

W, H = 720, 480
SEED = 70


def srgb_from_linear(v):
    v = np.clip(v, 0.0, 1.0)
    return np.where(v <= 0.0031308, 12.92 * v, 1.055 * np.power(v, 1 / 2.4) - 0.055)


def u8(a):
    return np.clip(np.rint(a), 0, 255).astype(np.uint8)


def gray(v):
    return np.full((H, W, 3), v, np.float64)


# 18 color patches: name, sRGB
PATCHES = [('red', (200, 40, 40)), ('green', (40, 160, 60)), ('blue', (40, 60, 190)), ('cyan', (40, 170, 190)),
           ('magenta', (180, 50, 160)), ('yellow', (225, 200, 40)), ('orange', (225, 120, 30)), ('purple', (110, 60, 150)),
           ('neutral 20', (52, 52, 52)), ('neutral 50', (118, 118, 118)), ('neutral 80', (200, 200, 200)),
           ('skin light', (226, 180, 150)), ('skin medium', (190, 135, 100)), ('skin dark', (120, 80, 60)),
           ('sky', (100, 150, 210)), ('foliage', (80, 110, 50)), ('grass', (110, 150, 60)), ('sand', (200, 180, 140))]


def tone():
    """A + B + C + G: full ramp, shadow ramp, highlight ramp, 21-step wedge and the 18 patches."""
    a = np.zeros((H, W, 3))
    x = np.linspace(0, 255, W)
    a[0:80] = x[None, :, None]                                    # band 0: 0..255 ramp
    a[80:160] = (x * 64 / 255)[None, :, None]                      # band 1: shadow ramp 0..64
    a[160:240] = (191 + x * 64 / 255)[None, :, None]               # band 2: highlight ramp 191..255
    steps = np.linspace(0, 255, 21)                                # band 3: 21 steps
    for i, s in enumerate(steps):
        a[240:320, i * W // 21:(i + 1) * W // 21] = s
    for i, (_, rgb) in enumerate(PATCHES):                         # bands 4-5: patches, 9 per row
        r, c = divmod(i, 9)
        a[320 + r * 80:400 + r * 80, c * 80:(c + 1) * 80] = rgb
    return a, dict(bands=[[0, 80, 'ramp 0-255'], [80, 160, 'shadow ramp 0-64'], [160, 240, 'highlight ramp 191-255'],
                          [240, 320, '21 steps'], [320, 480, 'patches 9 x 2']], patches=[p for p, _ in PATCHES])


def edges_texture():
    """D + E + F: edges, gratings and checkerboards, low-contrast detail on mid gray."""
    a = gray(118.0)
    yy, xx = np.mgrid[0:H, 0:W]
    a[0:160, 0:240] = np.where(xx[0:160, 0:240] < 120, 20, 235)[..., None]                      # vertical edge
    a[0:160, 240:480] = np.where((xx[0:160, 240:480] - 240) > (yy[0:160, 240:480] * 0.2 + 100), 235, 20)[..., None]
    a[0:160, 480:720] = np.where(yy[0:160, 480:720] < 80, 64, 192)[..., None]                    # gray edge
    for i, period in enumerate((2, 3, 4, 6, 8, 16)):                                            # gratings
        x0 = i * 120
        g = 118 + 100 * np.sign(np.sin(2 * np.pi * (xx[160:320, x0:x0 + 120]) / period))
        a[160:320, x0:x0 + 120] = g[..., None]
    for i, amp in enumerate((2, 4, 8, 16)):                                                     # low contrast
        x0 = i * 180
        g = 118 + amp * np.sign(np.sin(2 * np.pi * xx[320:480, x0:x0 + 180] / 12) * np.sin(2 * np.pi * yy[320:480, x0:x0 + 180] / 12))
        a[320:480, x0:x0 + 180] = g[..., None]
    return a, dict(regions={'edges': [0, 160], 'gratings 2,3,4,6,8,16 px': [160, 320], 'low contrast +-2,4,8,16': [320, 480]})


def noise():
    """J: seeded luma noise, chroma noise and isolated speckles on flat neutral fields (scene patterns, not sensor noise)."""
    rng = np.random.Generator(np.random.PCG64(SEED))
    a = gray(118.0)
    cols = [(0, 180), (180, 360), (360, 540), (540, 720)]
    # row 0: flat (reference) and luma sigma 4, 8, 16
    for (x0, x1), s in zip(cols, (0, 4, 8, 16)):
        a[0:160, x0:x1] += rng.normal(0, s, (160, x1 - x0))[..., None] if s else 0
    # row 1: chroma noise sigma 4, 8, 16 (zero-mean per channel difference, luma kept) and flat
    for (x0, x1), s in zip(cols, (0, 4, 8, 16)):
        if s:
            n = rng.normal(0, s, (160, x1 - x0, 3))
            n -= n.mean(axis=2, keepdims=True)
            a[160:320, x0:x1] += n
    # row 2: speckles (single pixels +-80) at densities 0, 0.2 %, 1 %, 4 %
    for (x0, x1), d in zip(cols, (0, 0.002, 0.01, 0.04)):
        m = rng.random((160, x1 - x0)) < d
        sign = np.where(rng.random((160, x1 - x0)) < 0.5, -80, 80)
        a[320:480, x0:x1] += (m * sign)[..., None]
    return a, dict(rows={'luma sigma 0,4,8,16': [0, 160], 'chroma sigma 0,4,8,16': [160, 320],
                         'speckle density 0,0.2,1,4 %': [320, 480]}, columns=cols, seed=SEED)


def skin():
    """H: skin-tone regions and non-skin regions carrying the same seeded texture."""
    rng = np.random.Generator(np.random.PCG64(SEED + 1))
    a = np.zeros((H, W, 3))
    tex = rng.normal(0, 6, (H, W))
    colors = [(226, 180, 150), (190, 135, 100), (120, 80, 60), (118, 118, 118), (80, 110, 50), (100, 150, 210)]
    for i, rgb in enumerate(colors):
        x0, x1 = i * W // 6, (i + 1) * W // 6
        a[:, x0:x1] = np.array(rgb, float)[None, None, :] * (1 + tex[:, x0:x1, None] / 118)
    a[200:280] = np.where((np.arange(W) // 10) % 2 == 0, 30, 220)[None, :, None]    # an edge band crossing all
    return a, dict(columns=['skin light', 'skin medium', 'skin dark', 'neutral', 'foliage', 'sky'], edge_band=[200, 280])


def nature():
    """I + K: a representative composed scene: sky gradient, foliage texture, a skin-colored disc, a gray card."""
    rng = np.random.Generator(np.random.PCG64(SEED + 2))
    a = np.zeros((H, W, 3))
    yy, xx = np.mgrid[0:H, 0:W]
    t = yy[:200] / 200.0
    a[:200] = (np.array([70, 120, 200])[None, None, :] * (1 - t[..., None]) + np.array([170, 200, 230])[None, None, :] * t[..., None])
    leaf = rng.normal(0, 1, (H - 200, W))
    a[200:] = np.array([70, 105, 45])[None, None, :] * (1 + 0.25 * leaf[..., None])
    disc = (xx - 540) ** 2 + (yy - 330) ** 2 < 70 ** 2
    a[disc] = (205, 150, 120)
    a[300:420, 60:200] = 118
    a[230:260, 300:420] = 245
    return a, dict(regions={'sky': [0, 200], 'foliage': [200, 480], 'skin disc': [540, 330, 70], 'gray card': [300, 420, 60, 200],
                            'white bar': [230, 260, 300, 420]})


def flat():
    """Track F: a uniform sRGB 40 field (linear 0.021), so the RAF's CFA mean is proportional to the integrated light."""
    return gray(40.0), dict(level=40)


SCENES = {'m70-tone': ('A B C G', tone), 'm70-detail': ('D E F', edges_texture), 'm70-noise': ('J', noise),
          'm70-skin': ('H', skin), 'm70-nature': ('I K', nature),
          'm70-flat': ('shutter', flat)}


def write_bmp(path, rgb):
    h, w, _ = rgb.shape
    stride = (w * 3 + 3) & ~3
    body = bytearray()
    for y in range(h - 1, -1, -1):
        row = rgb[y][:, ::-1].tobytes()
        body += row + b'\0' * (stride - len(row))
    import struct
    header = b'BM' + struct.pack('<IHHI', 54 + len(body), 0, 0, 54)
    info = struct.pack('<IiiHHIIiiII', 40, w, h, 1, 24, 0, len(body), 2835, 2835, 0, 0)
    Path(path).write_bytes(header + info + bytes(body))


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    index = {}
    for name, (category, make) in SCENES.items():
        a, layout = make()
        img = u8(a)
        write_bmp(out / f'{name}.bmp', img)
        index[name] = dict(category=category, sha256=hashlib.sha256((out / f'{name}.bmp').read_bytes()).hexdigest(),
                           size=[W, H], layout=layout, generator='reports/m70_tools/scenes.py')
    (out / 'scenes.json').write_text(json.dumps(index, indent=1))
    for k, v in index.items():
        print(k, v['category'], v['sha256'])


if __name__ == '__main__':
    main(sys.argv[1])
