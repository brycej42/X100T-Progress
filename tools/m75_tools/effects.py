# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: each effect at stock 3:2 and at L 65:24 (plan-size5), against its own no-effect twin. Read only.
    python reports/m75_tools/effects.py QUAL_DIR OUT.json

For each effect and aspect: the mean pixel change against the twin with the same scene, exposure and film (is it
visible); the 65:24 frame against the 1808-row center band of its 3:2 twin (a pixel-local effect gives 0); the box of
pixels changed by more than 40 (where a frame-relative effect lands); and every image's Exif consistency.

Runs (reports/m75_tools/runs.py groups fx5, fxneg, fx6, fx7). Kept but not read, with the reason:
  m75-e-negative-3x2: saved before its capture finished (no JPEG); NEGATIVE is read from m75-e2-negative-*.
  m75-e-halation-*: 1/500 f/8 peaks at 148, under HALATION's 244 threshold (no change at either aspect).
  m75-e-tone-*: the card file alone does not select half-step tone (no change); tone is read from m75-e3-tone-*."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m75_tools.image_geometry import describe, inconsistent  # noqa: E402

# effect: (run prefix, no-effect twin prefix); the aspect tag (-3x2 / -6524) is appended to both
EFFECTS = {
    'grain': ('m75-e-grain', 'm75-e3-none-detail'),
    'clarity': ('m75-e-clarity', 'm75-e3-none-detail'),
    'halation': ('m75-e3-halation-60f8', 'm75-e3-none-60f8'),
    'halation-60f4': ('m75-e3-halation-60f4', 'm75-e3-none-60f4'),
    'halation-ultra': ('m75-e4-halultra', 'm75-e3-none-60f8'),
    'chrome': ('m75-e-chrome', 'm75-e-none'),
    'leaks': ('m75-e-leaks', 'm75-e-none'),
    'borders': ('m75-e-borders', 'm75-e-none'),
    'stamp': ('m75-e-stamp', 'm75-e-none'),
    'negative': ('m75-e2-negative', 'm75-e-none'),
    'tone': ('m75-e3-tone', 'm75-e-none'),
    'mono': ('m75-e4-mono', 'm75-e4-mononone'),
}


def load(qual, name):
    path = sorted((qual / name).glob('save*/*.JPG'))[-1]
    return np.asarray(Image.open(path)).astype(np.int16), path


def measure(qual, run, twin):
    out = {}
    for tag in ('3x2', '6524'):
        a, pa = load(qual, f'{run}-{tag}')
        n, pn = load(qual, f'{twin}-{tag}')
        changed = np.abs(a - n).max(2) > 40
        ys, xs = np.nonzero(changed)
        out[tag] = dict(size=[a.shape[1], a.shape[0]], effect=round(float(np.abs(a - n).mean()), 3),
                        changed_fraction=round(float(changed.mean()), 4),
                        changed_box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(ys) else None,
                        consistent=not inconsistent(describe(pa)) and not inconsistent(describe(pn)))
    a, _ = load(qual, f'{run}-3x2')
    b, _ = load(qual, f'{run}-6524')
    top = (a.shape[0] - b.shape[0]) // 2
    out['band_vs_crop'] = round(float(np.abs(a[top:top + b.shape[0]] - b).mean()), 3)
    na, _ = load(qual, f'{twin}-3x2')
    nb, _ = load(qual, f'{twin}-6524')
    out['twin_band_vs_crop'] = round(float(np.abs(na[top:top + nb.shape[0]] - nb).mean()), 3)
    return out


def main():
    qual, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = {e: measure(qual, run, twin) for e, (run, twin) in EFFECTS.items()}
    out.write_text(json.dumps(rows, indent=1))
    for e, r in rows.items():
        print(e, r['3x2']['effect'], r['6524']['effect'], r['band_vs_crop'], r['twin_band_vs_crop'],
              r['6524']['changed_box'], r['3x2']['consistent'] and r['6524']['consistent'])


if __name__ == '__main__':
    main()
