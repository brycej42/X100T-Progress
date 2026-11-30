# SPDX-License-Identifier: GPL-2.0-or-later
"""M47 measurements of the halation SIZE and ULTRA runs on the bounded reference chart (read only).

Each run's camera JPEG is decoded and compared with the chart's OFF run (m47-chart-off). Geometry is test_chart.chart():
discs of radius 8/24/60/120 at (300,2450), (650,2450), (1100,2450), (1800,2550) in each half (dark ground Y 20 on the
left, mid gray Y 128 on the right, offset 2448), and a white block (x 300-1199) against black (x 1200-2099) in rows
2900-3263. Writes reports/m47-prov/halation.json.

Usage: python reports/m47_tools/analyze.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m47-prov/halation.json'
HALF = 2448
NAMES = ('strong-warm-realistic', 'strong-warm-medium', 'strong-warm-large', 'ultra-warm-realistic', 'ultra-warm-large',
         'strong-neutral-large', 'strong-red-large')


def ycc(name):
    path = sorted((RUNS / name).glob('*.JPG'))[-1]
    image = Image.open(path).convert('YCbCr')
    return [np.asarray(c).astype(np.float64) for c in image.split()]


def ray(added, offset):
    """Added luma right of the 120 px disc (center 1800,2550), rows 2540-2560, distance 1..520 from its edge."""
    x0 = offset + 1800 + 120
    band = added[2540:2561, x0:x0 + 520].mean(axis=0)
    return band


def radius(profile, level):
    """First distance (px from the disc edge) where the added luma falls below `level` and stays there."""
    above = np.nonzero(profile >= level)[0]
    return int(above[-1] + 1) if above.size else 0


def ring(added, cx, cy, r, d0, d1, offset=0):
    yy, xx = np.mgrid[2176:3264, 0:4896]
    dist = np.hypot(xx - offset - cx, yy - cy) - r
    mask = (dist >= d0) & (dist < d1) & (yy < 2890)
    return float(added[2176:3264][mask].mean())


def run_seconds(name):
    report = json.loads((RUNS / name / 'run.json').read_text())
    passes = report.get('passes', [])
    state = report.get('state', {})
    return dict(passes=passes, lease_used=state.get('lease_used'), lease_bytes=state.get('lease_bytes'),
                lease_skips=state.get('lease_skips'), halo_lit=state.get('halo_lit'), values=report['store']['sets'][7]['values'])


def main():
    off = ycc('m47-chart-off')
    white = off[0] >= 250
    out = {'reference': 'm47-chart-off', 'off': run_seconds('m47-chart-off')}
    for name in NAMES:
        y, cb, cr = ycc('m47-halo-' + name)
        added = y - off[0]
        dark, mid = ray(added, 0), ray(added, HALF)
        result = dict(
            profile_dark={d: round(float(dark[d - 1]), 2) for d in (5, 10, 20, 40, 80, 120, 160, 240, 320, 400, 480)},
            profile_mid={d: round(float(mid[d - 1]), 2) for d in (5, 10, 20, 40, 80, 120, 160, 240)},
            radius_dark={level: radius(dark, level) for level in (20, 10, 5, 2)},
            radius_mid={level: radius(mid, level) for level in (10, 5, 2)},
            ring_20_40_dark={r: round(ring(added, cx, cy, r, 20, 40), 2) for cx, cy, r in ((300, 2450, 8), (650, 2450, 24), (1100, 2450, 60), (1800, 2550, 120))},
            ring_4_40_dark_r60=round(ring(added, 1100, 2450, 60, 4, 40), 2),
            ring_4_40_mid_r60=round(ring(added, 1100, 2450, 60, 4, 40, HALF), 2),
            chroma_ring_dark_r120=dict(cb=round(ring(cb - off[1], 1800, 2550, 120, 4, 120), 2), cr=round(ring(cr - off[2], 1800, 2550, 120, 4, 120), 2)),
            flood_black_5_95=round(float(added[2950:3250, 1205:1295].mean()), 2),
            flood_black_95_400=round(float(added[2950:3250, 1295:1600].mean()), 2),
            new_clipped=int(((y >= 254.5) & ~white).sum()),
            far_dark_ground=round(float(added[2200:2300, 1300:1500].mean()), 2),
            run=run_seconds('m47-halo-' + name))
        out[name] = result
    OUT.write_text(json.dumps(out, indent=1))
    for name in NAMES:
        r = out[name]
        print(name, 'radius<5:', r['radius_dark'][5], 'r<2:', r['radius_dark'][2], 'd20:', r['profile_dark'][20], 'd120:', r['profile_dark'][120],
              'ring60:', r['ring_4_40_dark_r60'], 'flood:', r['flood_black_5_95'], 'clip+:', r['new_clipped'])


if __name__ == '__main__':
    main()
