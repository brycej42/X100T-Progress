# SPDX-License-Identifier: GPL-2.0-or-later
"""M78 Track F: VIGNETTE measured in the developed JPEGs (X100T_M78_VIGNETTE.md).

    python reports/m78_tools/vignette_measure.py QUAL_DIR OUT_JSON

For each m78-v-* run: the JPEG's digest and size, its radial luma profile (mean JPEG luma in 32 normalized-radius
bands about the image center, r / half diagonal), the corner falloff relative to the OFF run in linear light (EV, sRGB
decoding), and a banding measure: the largest step between neighboring bands after the smooth falloff is removed (a
quadratic fit in r^2), compared with the OFF run's. The mod's report words (x100t_fx_vignette) are read from the run's
PEEK of the state page when present."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BANDS = 32
EXPECTED_EV = {'weak': 1 / 3, 'medium': 2 / 3, 'strong': 1.0}


def srgb_to_linear(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def profile(path):
    image = Image.open(path)
    luma = np.asarray(image.convert('YCbCr'))[:, :, 0].astype(np.float64)
    h, w = luma.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - (w - 1) / 2, yy - (h - 1) / 2) / np.hypot((w - 1) / 2, (h - 1) / 2)
    band = np.minimum((r * BANDS).astype(int), BANDS - 1)
    sums = np.bincount(band.ravel(), luma.ravel(), BANDS)
    counts = np.bincount(band.ravel(), None, BANDS)
    means = sums / np.maximum(counts, 1)
    corners = np.concatenate([luma[:64, :64].ravel(), luma[:64, -64:].ravel(), luma[-64:, :64].ravel(), luma[-64:, -64:].ravel()])
    center = luma[h // 2 - 32:h // 2 + 32, w // 2 - 32:w // 2 + 32]
    return dict(size=[w, h], bands=[round(float(m), 3) for m in means], center=float(center.mean()), corner=float(corners.mean()))


def residual_step(bands):
    r = (np.arange(BANDS) + 0.5) / BANDS
    x = r * r
    coefficients = np.polyfit(x, bands, 2)
    residual = np.asarray(bands) - np.polyval(coefficients, x)
    return float(np.max(np.abs(np.diff(residual))))


def main(qual, out):
    qual = Path(qual)
    runs = {}
    for run in sorted(list(qual.glob('m78-v-*')) + list(qual.glob('m78-v2-*'))):
        if not run.is_dir():
            continue
        jpegs = sorted(run.rglob('*.JPG'))
        report = json.loads((run / 'report.json').read_text()) if (run / 'report.json').exists() else {}
        entry = dict(error=report.get('error'), jpegs=[str(j.relative_to(run)) for j in jpegs])
        if jpegs:
            data = jpegs[-1].read_bytes()
            entry.update(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), **profile(jpegs[-1]))
        runs[run.name] = entry
    def reference(name):
        """The OFF run of the same scene and frame: m78-v-off for m78-v-*, m78-v2-off-<tag> for m78-v2-*-<tag>."""
        if name.startswith('m78-v2-'):
            return runs.get('m78-v2-off-' + name.split('-')[-1], {})
        return runs.get('m78-v-off', {})

    for name, entry in runs.items():
        off = reference(name)
        if 'bands' not in entry:
            continue
        entry['banding_step'] = residual_step(entry['bands'])
        grade = name.split('-')[2]
        if 'bands' in off and grade != 'off':
            centre_ratio = srgb_to_linear(np.float64(entry['center'])) / srgb_to_linear(np.float64(off['center']))
            corner_ratio = srgb_to_linear(np.float64(entry['corner'])) / srgb_to_linear(np.float64(off['corner']))
            entry['center_ev'] = float(np.log2(centre_ratio))
            entry['corner_ev'] = float(np.log2(corner_ratio))
            entry['falloff_ev'] = entry['center_ev'] - entry['corner_ev']
            entry['banding_vs_off'] = entry['banding_step'] - off.get('banding_step', residual_step(off['bands']))
            if grade in EXPECTED_EV:
                entry['expected_falloff_ev'] = EXPECTED_EV[grade]
    off = runs.get('m78-v-off', {})
    summary = dict(off_equals_base=runs.get('m78-v-off', {}).get('sha256') == runs.get('m78-v-base', {}).get('sha256')
                   and 'sha256' in runs.get('m78-v-off', {}),
                   bad_equals_off=runs.get('m78-v-bad', {}).get('sha256') == off.get('sha256') and 'sha256' in off, runs=runs)
    Path(out).write_text(json.dumps(summary, indent=1))
    for name, entry in runs.items():
        print(name, entry.get('error'), entry.get('bytes'), entry.get('size'), round(entry.get('center', 0), 1),
              round(entry.get('corner', 0), 1), round(entry.get('falloff_ev', 0), 3), entry.get('expected_falloff_ev'),
              round(entry.get('banding_step', 0), 3), round(entry.get('banding_vs_off', 0), 3))
    print('off == base', summary['off_equals_base'], 'bad == off', summary['bad_equals_off'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
