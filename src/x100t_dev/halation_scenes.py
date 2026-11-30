# SPDX-License-Identifier: GPL-2.0-or-later
"""Synthetic scenes for comparing WARM, RED and NEUTRAL halation, and their measurements. Host only.

Scenes are packed Y0 Y1 Cb Cr planes at the camera's size. They test the mask and color response, not
film: RED is a CineStill-inspired approximation, and no matched film reference exists here.
"""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
W, H = 4896, 3264
COLORS = dict(warm=dict(gain=(96, 160, 256), warm=1, core_weight=150, red_weight=150, red_radius=7),
              red=dict(gain=(112, 192, 304), warm=2, core_weight=90, red_weight=200, red_radius=9),
              neutral=dict(gain=(48, 80, 128), warm=0, core_weight=150, red_weight=150, red_radius=7))


def oracle():
    spec = importlib.util.spec_from_file_location('x100t_halo_oracle', ROOT / 'adapted/x100t/halation/tests/oracle.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules['x100t_halo_oracle'] = module
    spec.loader.exec_module(module)
    return module


def canvas(luma, cb=128, cr=128):
    packed = np.empty((H, W // 2, 4), np.uint8)
    packed[:, :, 0] = packed[:, :, 1] = luma
    packed[:, :, 2], packed[:, :, 3] = cb, cr
    return packed


def disk(packed, cy, cx, radius, luma=255, cb=128, cr=128):
    y0, y1, x0, x1 = max(cy - radius, 0), min(cy + radius, H), max(cx // 2 - radius // 2 - 1, 0), min(cx // 2 + radius // 2 + 1, W // 2)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    inside = (yy - cy) ** 2 + (2 * xx - cx) ** 2 < radius ** 2
    region = packed[y0:y1, x0:x1]
    region[inside, 0] = region[inside, 1] = luma
    region[inside, 2], region[inside, 3] = cb, cr


def rectangle(packed, y0, y1, x0, x1, luma, cb=128, cr=128):
    region = packed[y0:y1, x0 // 2:x1 // 2]
    region[:, :, 0] = region[:, :, 1] = luma
    region[:, :, 2], region[:, :, 3] = cb, cr


def scenes():
    out = {}
    p = canvas(24)
    for cy, cx in ((800, 1000), (800, 2400), (800, 3800), (2400, 1000), (2400, 2400), (2400, 3800)):
        disk(p, cy, cx, 14)
    out['point_lights'] = (p, (800, 1000, 14))
    p = canvas(30)
    rectangle(p, 900, 2300, 1800, 3100, 255)
    out['clipped_window'] = (p, (900, 1800, 0))
    p = canvas(18)
    rectangle(p, 2000, H, 0, W, 40)
    disk(p, 1900, 2100, 60)
    disk(p, 1900, 2800, 60)
    out['headlights'] = (p, (1900, 2100, 60))
    p = canvas(22)
    rectangle(p, 1500, 1540, 800, 4100, 255, cb=110, cr=220)
    rectangle(p, 1800, 1840, 800, 4100, 255, cb=210, cr=90)
    out['neon'] = (p, (1500, 2400, 0))
    p = canvas(28)
    disk(p, 1100, 2000, 45)
    rectangle(p, 1300, 2400, 2100, 3000, 170, cb=112, cr=150)
    out['skin_near_light'] = (p, (1100, 2000, 45))
    p = canvas(205)
    rectangle(p, 1000, 2200, 1500, 3400, 238)
    disk(p, 1600, 2400, 200, luma=250)
    out['white_wall'] = (p, None)
    out['dark_only'] = (canvas(20), None)
    p = canvas(14)
    rng = np.random.default_rng(5)
    for _ in range(40):
        disk(p, int(rng.integers(100, H - 100)), int(rng.integers(100, W - 100)), int(rng.integers(6, 40)))
    rectangle(p, 2600, 2900, 400, 4400, 90)
    out['night'] = (p, None)
    return out


def rgb(packed):
    y = packed[:, :, :2].astype(np.float64).mean(axis=2)
    cb = packed[:, :, 2].astype(np.float64) - 128
    cr = packed[:, :, 3].astype(np.float64) - 128
    return np.clip(np.stack([y + 1.402 * cr, y - 0.344 * cb - 0.714 * cr, y + 1.772 * cb], axis=-1), 0, 255)


def measure(before, after, source):
    delta_y = after[:, :, :2].astype(np.int16).mean(axis=2) - before[:, :, :2].astype(np.int16).mean(axis=2)
    delta_cr = after[:, :, 3].astype(np.int16) - before[:, :, 3].astype(np.int16)
    delta_cb = after[:, :, 2].astype(np.int16) - before[:, :, 2].astype(np.int16)
    changed = (np.abs(delta_y) >= 1) | (delta_cr != 0) | (delta_cb != 0)
    row = dict(changed_fraction=round(float(changed.mean()), 5), max_luma_add=round(float(delta_y.max()), 1), mean_cr_shift=round(float(delta_cr[changed].mean()), 2) if changed.any() else 0,
               mean_cb_shift=round(float(delta_cb[changed].mean()), 2) if changed.any() else 0)
    if source and source[2]:
        cy, cx, radius = source
        a, b = rgb(before), rgb(after)
        profile = {}
        for offset in (30, 80, 160, 280):
            y = min(cy + radius + offset, H - 1)
            d = (b - a)[y, cx // 2]
            profile[offset] = [round(float(v), 1) for v in d]
        row['rgb_change_by_distance'] = profile
        column = np.abs(delta_y[cy:, cx // 2]) + np.abs(delta_cr[cy:, cx // 2])
        reach = np.flatnonzero(column > 0)
        row['reach_pixels'] = int(reach[-1]) - radius if len(reach) else 0
    return row


def run(strength=2, colors=COLORS):
    o = oracle()
    results = {}
    for name, (packed, source) in scenes().items():
        results[name] = {}
        for color, values in colors.items():
            config = o.Config(gain=values['gain'][strength], warm=values['warm'], core_weight=values['core_weight'], red_weight=values['red_weight'], red_radius=values['red_radius'])
            out, _ = o.process(packed, config)
            results[name][color] = measure(packed, out, source)
    return results


if __name__ == '__main__':
    report = run()
    target = Path(sys.argv[1])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=1))
    for scene, rows in report.items():
        for color, row in rows.items():
            print(scene, color, row)
