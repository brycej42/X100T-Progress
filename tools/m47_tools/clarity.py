# SPDX-License-Identifier: GPL-2.0-or-later
"""M47 measurements of CLARITY on the bounded reference chart (read only). Each run's camera JPEG (YCbCr) against the
chart's OFF run (m47-chart-off). Chart bands (test_chart.chart): gray steps rows 0-543 (16 steps of 306 px), ramp
544-1087, color patches 1088-1631, gratings 1632-2175 on mid gray (periods 2, 4, 8, 16, 32, 64 in sevenths of the
width, then a checkerboard), dark/mid ground with discs and a white/black edge (x 300-1199 white, 1200-2099 black,
rows 2900-3263). Writes reports/m47-prov/clarity.json.

Usage: python reports/m47_tools/clarity.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
R = DEV / 'reports/custom-run'
RUNS = ('0', 'plus2', 'plus5', 'minus3', 'minus5')
SEVENTH = 4896 // 7


def ycc(name):
    image = Image.open(sorted((R / name).glob('*.JPG'))[-1])
    image.draft('YCbCr', image.size)          # the decoder's own YCbCr planes, without a round trip through RGB
    return [np.asarray(c).astype(np.float64) for c in image.split()]


def state(name):
    report = json.loads((R / name / 'run.json').read_text())
    p = report['passes'][0] if report['passes'] else {}
    return dict(clarity=report['store'].get('clarity'), values=report['store']['sets'][7]['values'],
                instructions=p.get('end_instructions', 0) - p.get('start_instructions', 0),
                ticks=p.get('end_ticks', 0) - p.get('start_ticks', 0), lease_used=report['state'].get('lease_used'),
                lease_releases=report['state'].get('lease_releases'))


def main():
    off = ycc('m47-chart-off')
    out = {'off': state('m47-chart-off')}
    for name in RUNS:
        y, cb, cr = ycc('m47-clarity-' + name)
        d = y - off[0]
        gratings = {}
        for k, period in enumerate((2, 4, 8, 16, 32, 64)):
            region = (slice(1700, 2100), slice(k * SEVENTH + 40, (k + 1) * SEVENTH - 40))
            gratings[period] = round(float(y[region].std() / max(off[0][region].std(), 1e-6)), 3)
        # Step edges: the 15 boundaries at x = 306 k in rows 100-440; deviation within 64 px either side.
        steps = []
        for k in range(1, 16):
            x = 306 * k
            steps.append(float(np.abs(d[100:440, x - 64:x + 64]).max()))
        result = dict(
            grating_amplitude_ratio=gratings,
            step_edge_max_abs_change=round(max(steps), 1),
            step_interior_mean_abs_change=round(float(np.abs(d[100:440, 120:186]).mean()), 2),
            ramp_mean_abs_change=round(float(np.abs(d[600:1030, 200:4700]).mean()), 2),
            hard_edge_black_side=round(float(d[2950:3250, 1205:1265].mean()), 2),
            hard_edge_white_side=round(float(d[2950:3250, 1135:1195].mean()), 2),
            patches_mean_abs_change=round(float(np.abs(d[1150:1570]).mean()), 2),
            chroma_max_abs_change=round(float(max(np.abs(cb - off[1]).max(), np.abs(cr - off[2]).max())), 2),
            new_black=int(((y <= 0.5) & (off[0] > 0.5)).sum()), new_white=int(((y >= 254.5) & (off[0] < 254.5)).sum()),
            new_black_from={int(v): int(c) for v, c in zip(*np.unique(off[0][(y <= 0.5) & (off[0] > 0.5)], return_counts=True))},
            new_white_from={int(v): int(c) for v, c in zip(*np.unique(off[0][(y >= 254.5) & (off[0] < 254.5)], return_counts=True))},
            dark_ground_mean_abs_change=round(float(np.abs(d[2200:2300, 1300:1500]).mean()), 2),
            identical_to_off=bool((np.asarray(y) == off[0]).all() and (cb == off[1]).all() and (cr == off[2]).all()),
            run=state('m47-clarity-' + name))
        out[name] = result
        print(name, {k: v for k, v in result.items() if k != 'run'})
    allfx = state('m47-all-effects')
    out['all_effects'] = allfx
    print('all effects', allfx)
    (DEV / 'reports/m47-prov/clarity.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
