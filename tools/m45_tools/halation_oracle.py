# SPDX-License-Identifier: GPL-2.0-or-later
"""M45: is halation's flooding beside large white areas the engine's design or an integration defect? Runs the halation
engine's own NumPy oracle (adapted/x100t/halation/tests/oracle.py, authorized; imported, not copied) on the reference
chart with STRENGTH STRONG, COLOR WARM (the configuration adapted/x100t/halation/setting.c builds for a 4896-wide plane),
and compares its predicted luma change with the camera JPEG's (m45-route-halo-strong-warm against m45-chart-off) in the
same regions: beside the hard white/black edges, around the discs, and in plain dark and mid ground. Read only. Writes
reports/m45-prov/halation_oracle.json.

Usage: python reports/m45_tools/halation_oracle.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'adapted/x100t/halation/tests')]
from x100t_dev import test_chart as T  # noqa: E402
import oracle  # noqa: E402

RUNS = DEV / 'reports/custom-run'
REGIONS = {
    'dark edge, black side 0-95 px': (slice(2950, 3200), slice(1205, 1300)),
    'mid edge, black side 0-95 px': (slice(2950, 3200), slice(2448 + 1205, 2448 + 1300)),
    'dark edge, black side 400-500 px': (slice(2950, 3200), slice(1600, 1700)),
    'ring 4-40 px beside the 60 px disc, dark ground': None,
    'plain dark ground far from highlights': (slice(2250, 2350), slice(1500, 1700)),
    'plain mid ground far from highlights': (slice(2250, 2350), slice(2448 + 1500, 2448 + 1700)),
}


def ring_mask(h, w, cx, cy, lo, hi):
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(yy - cy, xx - cx)
    return (r >= lo) & (r < hi)


def main():
    y, cb, cr = T.chart()
    packed = np.stack([y[:, 0::2], y[:, 1::2], cb[:, 0::2], cr[:, 0::2]], -1).astype(np.uint8)
    c = oracle.Config(gain=256, warm=1, red_radius=7, core_weight=150, red_weight=150, reduction=16)
    out, _ = oracle.process(packed, c)
    predicted = out[:, :, :2].reshape(T.HEIGHT, T.WIDTH).astype(int) - y.astype(int)
    on = np.asarray(Image.open(sorted((RUNS / 'm45-route-halo-strong-warm').glob('*.JPG'))[0]).convert('YCbCr')).astype(int)[..., 0]
    off = np.asarray(Image.open(sorted((RUNS / 'm45-chart-off').glob('*.JPG'))[0]).convert('YCbCr')).astype(int)[..., 0]
    measured = on - off
    rows = {}
    ring = ring_mask(T.HEIGHT, T.WIDTH, 1100, 2450, 64, 100)
    for name, region in REGIONS.items():
        mask = ring if region is None else region
        rows[name] = dict(oracle=round(float(predicted[mask].mean()), 2), camera_jpeg=round(float(measured[mask].mean()), 2))
    agreement = round(float(np.corrcoef(predicted[::8, ::8].ravel(), measured[::8, ::8].ravel())[0, 1]), 4)
    out = dict(config=dict(gain=256, warm=1, red_radius=7, core_weight=150, reduction=16), regions=rows,
               whole_plane_correlation=agreement,
               whole_plane_mean=dict(oracle=round(float(predicted.mean()), 3), camera_jpeg=round(float(measured.mean()), 3)))
    (DEV / 'reports/m45-prov/halation_oracle.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
