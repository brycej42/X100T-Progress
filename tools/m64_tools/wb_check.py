# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 checks: WB SHIFT across films on the kept emulator runs (reports/custom-run/m64-w-*, wb_jobs.py). Each run shot
the camera-side reference scene six times, after applying recipes WB0-WB5 (DAYLIGHT, shifts (0,0), R+6, R-6, B+6, B-6,
R+6 B-6). Regions are read in the scene's own layout (test_chart.film_scene: five bands; band 0 twelve gray steps,
band 2 the 18 PATCHES). Read only. Usage: python reports/m64_tools/wb_check.py [--json OUT]"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS  # noqa: E402
from m57_tools.check import report  # noqa: E402
from m64_tools.wb_jobs import FILMS, SHIFTS  # noqa: E402
from x100t_dev import test_chart as T  # noqa: E402

GRAYS = range(3, 10)          # mid gray steps (scene 69..207 before the film's curve); black and white clip
SCENES = {'gray': None, 'skin': ('skin light', 'skin medium', 'skin dark'), 'saturated': ('red', 'green', 'blue'),
          'warm': ('orange', 'yellow'), 'cool': ('sky', 'cyan'), 'low-key': ('neutral 20', 'skin dark'),
          'highlight': ('neutral 80', 'skin light')}
LIMIT = 0.02                  # |ln ratio| a shift must move gray by (2 %), in its own direction
MONO_CHROMA = 1.0             # ACROS: |mean Cb-128|, |mean Cr-128| on every gray step, every shot


def shots(run):
    return sorted((RUNS / run).glob('DSCF*.JPG'))


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(float)


def ycc(path):
    im = Image.open(path)
    im.draft('YCbCr', im.size)
    return np.asarray(im).astype(float)


def box(image, band, k, n):
    h, w = image.shape[:2]
    b = h / 5
    return image[int(b * (band + 0.2)):int(b * (band + 0.8)), int(w * (k + 0.2) / n):int(w * (k + 0.8) / n)].reshape(-1, image.shape[2]).mean(0)


def ratios(image, region):
    """(ln R/G, ln B/G) of a region's mean RGB."""
    if region is None:
        v = np.mean([box(image, 0, k, 12) for k in GRAYS], 0)
    else:
        names = [name for name, _ in T.PATCHES]
        v = np.mean([box(image, 2, names.index(p), len(T.PATCHES)) for p in region], 0)
    v = np.maximum(v, 1.0)
    return math.log(v[0] / v[1]), math.log(v[2] / v[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {'films': {}}

    def check(name, condition):
        checks.append((name, bool(condition)))

    for label in FILMS:
        run = f'm64-w-{label}'
        rep = report(run)
        files = shots(run)
        entry = out['films'][label] = {'run': run, 'failure': (rep or {'failure': 'no report'}).get('failure'), 'shots': len(files)}
        check(f'{label}: run completed with six shots', entry['failure'] is None and len(files) == len(SHIFTS))
        if len(files) != len(SHIFTS):
            continue
        images = [rgb(f) for f in files]
        delta = {}
        for scene, region in SCENES.items():
            base = ratios(images[0], region)
            delta[scene] = [[round(a - b, 4) for a, b in zip(ratios(im, region), base)] for im in images[1:]]
        entry['delta'] = delta
        entry['distinct'] = [bool(np.any(im != images[0])) for im in images[1:]]
        if label == 'acros':
            planes = [ycc(f) for f in files]
            worst = max(abs(box(p, 0, k, 12)[c] - 128) for p in planes for k in range(12) for c in (1, 2))
            entry['chroma_max'] = round(float(worst), 3)
            entry['luma'] = [[round(float(box(p, 0, k, 12)[0]), 2) for k in GRAYS] for p in planes]
            check(f'acros: every shot stays neutral (|Cb-128|, |Cr-128| <= {MONO_CHROMA} on all 12 gray steps)', worst <= MONO_CHROMA)
            continue
        g = delta['gray']
        r_up, r_down, b_up, b_down, both = g
        check(f'{label}: every shifted recipe changes the picture', all(entry['distinct']))
        check(f'{label}: R+6 raises R/G on gray, more than it moves B/G', r_up[0] > LIMIT and abs(r_up[1]) < r_up[0])
        check(f'{label}: R-6 lowers R/G on gray, more than it moves B/G', r_down[0] < -LIMIT and abs(r_down[1]) < -r_down[0])
        check(f'{label}: B+6 raises B/G on gray, more than it moves R/G', b_up[1] > LIMIT and abs(b_up[0]) < b_up[1])
        check(f'{label}: B-6 lowers B/G on gray, more than it moves R/G', b_down[1] < -LIMIT and abs(b_down[0]) < -b_down[1])
        check(f'{label}: R+6 B-6 raises R/G and lowers B/G on gray', both[0] > LIMIT and both[1] < -LIMIT)
        # The same direction on every other scene region (skin, saturated, warm, cool, low-key, highlight).
        entry['agree'] = {scene: [d[0][0] > 0, d[1][0] < 0, d[2][1] > 0, d[3][1] < 0, d[4][0] > 0 and d[4][1] < 0]
                          for scene, d in delta.items() if scene != 'gray'}
        out['films'][label] = entry
    provia = out['films'].get('provia', {}).get('delta', {}).get('gray')
    if provia:
        for label, entry in out['films'].items():
            gray = entry.get('delta', {}).get('gray')
            if label in ('provia', 'acros') or not gray:
                continue
            entry['vs_provia'] = [round(gray[i][c] / provia[i][c], 3) if provia[i][c] else None
                                  for i, c in ((0, 0), (1, 0), (2, 1), (3, 1))]
    out['checks'] = checks
    failed = [n for n, c in checks if not c]
    for name, c in checks:
        print('PASS' if c else 'FAIL', name)
    for label, entry in out['films'].items():
        if 'agree' in entry:
            off = {s: a for s, a in entry['agree'].items() if not all(a)}
            print(f'  {label}: regions not following gray: {off or "none"}; vs PROVIA {entry.get("vs_provia")}')
    print(f'{len(checks) - len(failed)} of {len(checks)} checks pass')
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, default=str) + '\n')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
