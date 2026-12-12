# SPDX-License-Identifier: GPL-2.0-or-later
"""M68 Track A: measurements of RAW CONVERSION output of the spatial scene RAF (m52-c-raw-l32, test_chart.film_scene
at 0.67 entering at the approved emulator's sensor). Regions follow film_scene's layout (720 x 480 scaled to the
4896 x 3264 frame): band 0 gray steps, 1 gray ramp, 2 the 18 PATCHES, 3 gratings (periods 2, 4, 8, 16) and a
checkerboard, 4 bright discs on a dark (left) and mid-gray (right) ground. Each patch is measured in its central half.

    python reports/m68_tools/scene_measure.py QUAL_DIR OUT.json

For each m68-r-E run with a converted JPEG (save's DSCF0002.JPG): per-patch mean RGB, chroma (CIELAB C*), hue (h°)
and L*, differences against m68-r-off (or m68-r-acros for MONOCHROMATIC COLOR), grating contrast (luma standard
deviation per grating), disc surround (mean RGB in a ring 1.5-3 radii around each disc on the dark ground), and the
counts of changed pixels."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
PATCHES = ['red', 'green', 'blue', 'cyan', 'magenta', 'yellow', 'red half', 'green half', 'blue half', 'neutral 20',
           'neutral 50', 'neutral 80', 'skin light', 'skin medium', 'skin dark', 'sky', 'foliage', 'orange']
SCENE_W, SCENE_H = 720, 480
DISCS = ((60, 4), (150, 10), (260, 22))


def lab(rgb):
    c = np.asarray(rgb, np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return L, a, b


def regions(img):
    h, w, _ = img.shape
    sx, sy = w / SCENE_W, h / SCENE_H
    band = SCENE_H // 5
    out = {}
    pw = SCENE_W // len(PATCHES)
    for k, name in enumerate(PATCHES):
        x0, x1 = k * pw, (k + 1) * pw
        y0, y1 = 2 * band, 3 * band
        cx0, cx1 = x0 + (x1 - x0) / 4, x1 - (x1 - x0) / 4
        cy0, cy1 = y0 + (y1 - y0) / 4, y1 - (y1 - y0) / 4
        out[name] = img[int(cy0 * sy):int(cy1 * sy), int(cx0 * sx):int(cx1 * sx)]
    gw = SCENE_W // 5
    for k, period in enumerate((2, 4, 8, 16)):
        out[f'grating {period}'] = img[int((3 * band + 8) * sy):int((4 * band - 8) * sy), int((k * gw + 8) * sx):int(((k + 1) * gw - 8) * sx)]
    out['checker'] = img[int((3 * band + 8) * sy):int((4 * band - 8) * sy), int((4 * gw + 8) * sx):int((SCENE_W - 8) * sx)]
    for k in range(12):
        x0 = k * SCENE_W / 12
        out[f'step {k}'] = img[int(10 * sy):int((band - 10) * sy), int((x0 + 10) * sx):int((x0 + SCENE_W / 12 - 10) * sx)]
    return out


def ring(img, cx, cy, r, inner, outer):
    h, w, _ = img.shape
    sx, sy = w / SCENE_W, h / SCENE_H
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx / sx - cx), (yy / sy - cy))
    mask = (d >= inner * r) & (d < outer * r)
    return img[mask]


def measure(path):
    img = np.asarray(Image.open(path).convert('RGB'), np.float64)
    out = {}
    for name, region in regions(img).items():
        mean = region.reshape(-1, 3).mean(axis=0)
        L, a, b = lab(mean)
        luma = region.reshape(-1, 3) @ np.array([0.299, 0.587, 0.114])
        out[name] = dict(rgb=[round(float(v), 2) for v in mean], L=round(float(L), 2), C=round(float(np.hypot(a, b)), 2),
                         h=round(float(np.degrees(np.arctan2(b, a)) % 360), 1), luma_std=round(float(luma.std()), 3))
    band = SCENE_H // 5
    cy = 4 * band + band // 2
    small = img[::4, ::4]           # rings on a quarter-resolution view
    for cx, r in DISCS:
        core = ring(small, cx, cy, r, 0, 0.6).mean(axis=0)
        near = ring(small, cx, cy, r, 1.3, 2.0).mean(axis=0)
        far = ring(small, cx, cy, r, 2.5, 3.5).mean(axis=0)
        out[f'disc {r} dark'] = dict(core=[round(float(v), 2) for v in core], near=[round(float(v), 2) for v in near],
                                     far=[round(float(v), 2) for v in far])
    return img, out


def compare(qual, out):
    qual = Path(qual)
    base = {}
    result = {}
    for ref in ('m68-r-off', 'm68-r-acros'):
        p = qual / ref / 'save0' / 'DSCF0002.JPG'
        if p.exists():
            base[ref] = measure(p)
    for run in sorted(qual.glob('m68-r-*')):
        if not run.is_dir() or run.name.endswith('pilot1'):
            continue
        saves = sorted(run.glob('save*/DSCF0002.JPG'))
        if not saves:
            result[run.name] = dict(converted=False)
            continue
        img, m = measure(saves[-1])
        ref = 'm68-r-acros' if run.name in ('m68-r-mono',) else 'm68-r-off'
        entry = dict(converted=True, size=list(img.shape[1::-1]), measures=m)
        if ref in base and run.name != ref:
            bimg, bm = base[ref]
            diff = np.abs(img - bimg).max(axis=2)
            entry['against'] = ref
            entry['changed_fraction'] = round(float((diff > 2).mean()), 5)
            entry['mean_abs_diff'] = round(float(np.abs(img - bimg).mean()), 4)
            entry['delta'] = {k: dict(dL=round(m[k]['L'] - bm[k]['L'], 2), dC=round(m[k]['C'] - bm[k]['C'], 2),
                                      dh=round(((m[k]['h'] - bm[k]['h'] + 180) % 360) - 180, 1),
                                      dstd=round(m[k]['luma_std'] - bm[k]['luma_std'], 3))
                              for k in m if 'L' in m[k]}
            entry['disc_delta'] = {k: dict(near=[round(a - b, 2) for a, b in zip(m[k]['near'], bm[k]['near'])],
                                           far=[round(a - b, 2) for a, b in zip(m[k]['far'], bm[k]['far'])])
                                   for k in m if k.startswith('disc')}
        result[run.name] = entry
    Path(out).write_text(json.dumps(result, indent=1))
    return result


if __name__ == '__main__':
    r = compare(sys.argv[1], sys.argv[2])
    for k, v in r.items():
        print(k, v.get('converted'), v.get('changed_fraction'), v.get('mean_abs_diff'))
