# SPDX-License-Identifier: GPL-2.0-or-later
"""M52: film measurements on the camera-side scene (test_chart.film_scene, 720 x 480, five bands of 96 rows), from a
run's newest decoded JPEG resampled to scene geometry (box filter; the scene fills the frame). Values are nominal sRGB
-> CIELAB (D65), the color space of the stock JPEG. Emulator evidence; X-E2 sensor data, so not X100T color.

Regions: 12 gray steps (scene values 0, 23, ... 253); the 18 test_chart.PATCHES; dark ground (20) and mid ground (128)
away from the discs; the largest bright disc on each ground.
Usage: python reports/m52_tools/measure.py RUN [RUN ...]"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src')]
RUNS = DEV / 'reports/custom-run'
W, H, BAND = 720, 480, 96
PATCH_NAMES = ('red', 'green', 'blue', 'cyan', 'magenta', 'yellow', 'red half', 'green half', 'blue half', 'neutral 20',
               'neutral 50', 'neutral 80', 'skin light', 'skin medium', 'skin dark', 'sky', 'foliage', 'orange')
SATURATED = PATCH_NAMES[:6] + ('orange',)
NEUTRAL = ('neutral 20', 'neutral 50', 'neutral 80')


def jpeg(run):
    files = sorted((RUNS / run).glob('*.JPG'))
    return files[-1] if files else None


def lab(rgb8):
    rgb = np.asarray(rgb8, float) / 255
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    xyz = lin @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def regions(img):
    """name -> (pixels N x 3) in scene coordinates."""
    out = {}
    step = W // 12
    for k in range(12):
        out[f'step {k}'] = img[16:BAND - 16, k * step + 12:(k + 1) * step - 12]
    pw = W // 18
    for k, name in enumerate(PATCH_NAMES):
        out[name] = img[2 * BAND + 16:3 * BAND - 16, k * pw + 8:(k + 1) * pw - 8]
    out['dark ground'] = img[4 * BAND + 8:H - 8, 300:350]
    out['mid ground'] = img[4 * BAND + 8:H - 8, W // 2 + 300:W // 2 + 350]
    cy = 4 * BAND + BAND // 2
    out['disc on dark'] = img[cy - 8:cy + 8, 252:268]
    out['disc on mid'] = img[cy - 8:cy + 8, W // 2 + 252:W // 2 + 268]
    return {k: v.reshape(-1, 3) for k, v in out.items()}


def measure(run):
    path = jpeg(run)
    if path is None:
        return None
    full = Image.open(path).convert('RGB')
    pixels = np.asarray(full)
    img = np.asarray(full.resize((W, H), Image.BOX), float)
    reg = regions(img)
    mean = {k: v.mean(0) for k, v in reg.items()}
    L = {k: lab(v) for k, v in mean.items()}
    steps = np.array([L[f'step {k}'] for k in range(12)])
    chroma = lambda v: float(np.hypot(v[1], v[2]))
    hue = lambda v: float(np.degrees(np.arctan2(v[2], v[1])) % 360)
    patches = {n: dict(rgb=[round(float(c), 2) for c in mean[n]], lab=[round(float(c), 2) for c in L[n]],
                       chroma=round(chroma(L[n]), 2), hue=round(hue(L[n]), 1)) for n in PATCH_NAMES}
    sep = [float(np.linalg.norm(L[a] - L[b])) for i, a in enumerate(PATCH_NAMES) for b in PATCH_NAMES[i + 1:]]
    ramp = lab(img[BAND + 16:2 * BAND - 16, 8:W - 8].mean(0))
    dark_px, disc_px = reg['dark ground'], reg['disc on mid']
    return dict(
        run=run, jpeg=path.name, size=list(full.size), pixels_sha256=hashlib.sha256(pixels.tobytes()).hexdigest(),
        neutral_L=[round(float(v), 2) for v in steps[:, 0]],
        neutral_chroma=[round(chroma(v), 2) for v in steps],
        neutral_chroma_max=round(max(chroma(v) for v in steps), 2),
        shadow_contrast=round(float(steps[2, 0] - steps[1, 0]), 2),
        midtone_contrast=round(float(steps[7, 0] - steps[4, 0]), 2),
        highlight_compression=round(float(steps[11, 0] - steps[9, 0]), 2),
        black=round(float(L['dark ground'][0]), 2), white=round(float(L['disc on mid'][0]), 2),
        black_clip=round(float((dark_px.max(1) <= 2).mean()), 4), white_clip=round(float((disc_px.min(1) >= 253).mean()), 4),
        saturation=round(float(np.mean([patches[n]['chroma'] for n in SATURATED])), 2),
        skin=[patches[n]['lab'] for n in ('skin light', 'skin medium', 'skin dark')],
        separation=round(float(np.mean(sep)), 2),
        ramp_monotonic=bool(np.all(np.diff(ramp[:, 0]) > -0.25)),
        ramp_largest_step=round(float(np.diff(ramp[:, 0]).max()), 2),
        patches=patches)


def delta(a, b):
    """Mean and max CIE76 over the 18 patches and the 12 steps between two measurements."""
    la = [a['patches'][n]['lab'] for n in PATCH_NAMES]
    lb = [b['patches'][n]['lab'] for n in PATCH_NAMES]
    d = np.linalg.norm(np.array(la) - np.array(lb), axis=1)
    dn = np.abs(np.array(a['neutral_L']) - np.array(b['neutral_L']))
    return dict(patch_dE_mean=round(float(d.mean()), 2), patch_dE_max=round(float(d.max()), 2),
                neutral_dL_mean=round(float(dn.mean()), 2), identical=a['pixels_sha256'] == b['pixels_sha256'])


if __name__ == '__main__':
    for name in sys.argv[1:]:
        m = measure(name)
        print(json.dumps({k: v for k, v in (m or {}).items() if k != 'patches'}))
