# SPDX-License-Identifier: GPL-2.0-or-later
"""M47: halation LARGE and clarity +3 at all nine IMAGE SIZEs (read only). Each size's JPEG against the L 3:2 shot with
the same setting and the OFF shot, both cropped and resampled to that size: halation over the chart's light-source band,
clarity at each size against the same size without clarity (halation LARGE), in rows no light reaches. Writes reports/m47-prov/sizes.json."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
R = DEV / 'reports/custom-run'


def jpg(name):
    return Image.open(sorted((R / name).glob('*.JPG'))[-1]).convert('L')


def compare(prefix, reference, rows_of, cols_of):
    effect, off = jpg(reference), jpg('m47-chart-off')
    out = {}
    for k in range(9):
        name = f'{prefix}{k}'
        image = jpg(name)
        w, h = image.size
        # The plane is cropped to the aspect, centered, before resizing: crop the references the same way.
        scale = min(4896 / w, 3264 / h)
        cw, ch = round(w * scale), round(h * scale)
        box = ((4896 - cw) // 2, (3264 - ch) // 2, (4896 - cw) // 2 + cw, (3264 - ch) // 2 + ch)
        a = np.asarray(image).astype(float)
        ref = {n: np.asarray(im.crop(box).resize((w, h), Image.BILINEAR)).astype(float) for n, im in (('effect', effect), ('off', off))}
        rows, cols = rows_of(h), cols_of(w)
        out[name] = dict(size=[w, h], vs_large=round(float(np.abs(a[rows, cols] - ref['effect'][rows, cols]).mean()), 2),
                         vs_off=round(float(np.abs(a[rows, cols] - ref['off'][rows, cols]).mean()), 2))
        print(name, out[name])
    return out


def main():
    out = compare('m47-large-size', 'm47-halo-strong-warm-large', lambda h: slice(int(h * 0.68), int(h * 0.88)), lambda w: slice(0, w))
    # Clarity at each size against halation LARGE at the same size (no clarity), over the gratings' rows 1700-1900, where
    # no light source is near and halation adds nothing: clarity's own effect at that size, without resampling.
    for k in range(9):
        c, l = jpg(f'm47-clarity-size{k}'), jpg(f'm47-large-size{k}')
        w, h = c.size
        rows = slice(int(h * 1700 / 3264), int(h * 1900 / 3264))
        state = json.loads((R / f'm47-clarity-size{k}' / 'run.json').read_text())['store']['clarity']
        out[f'm47-clarity-size{k}'] = dict(size=[w, h], vs_no_clarity=round(float(np.abs(
            np.asarray(c).astype(float)[rows] - np.asarray(l).astype(float)[rows]).mean()), 2), clarity=state)
        print(f'm47-clarity-size{k}', out[f'm47-clarity-size{k}'])
    (DEV / 'reports/m47-prov/sizes.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
