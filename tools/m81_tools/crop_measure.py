# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 4.3 CROP (X100T_M81_NATIVE_CROP.md): locates each CROP output in its source. For every source window centered
at (cx, cy) of width w (height w / output aspect), the window is scaled to the output size and compared (PSNR, both at
1/4 scale); the best window over a grid of widths and centers is reported, with the file and Exif sizes.
    python reports/m81_tools/crop_measure.py   -> reports/m81-prov/crop/measure.json"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
OUT = Path(__file__).resolve().parents[2] / 'reports/m81-prov/crop/measure.json'


def psnr(a, b):
    return float(10 * np.log10(255 ** 2 / np.mean((a - b) ** 2)))


def locate(src, out):
    ow, oh = out.size
    o = np.asarray(out.convert('L').resize((ow // 4, oh // 4), Image.BOX), float)
    sw, sh = src.size
    best = None
    for w in range(ow // 2, sw + 1, 32):
        h = round(w * oh / ow)
        if h > sh:
            break
        for cx in range(w // 2, sw - w // 2 + 1, 48):
            for cy in range(h // 2, sh - h // 2 + 1, 48):
                box = (cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h)
                s = np.asarray(src.crop(box).convert('L').resize(o.shape[::-1], Image.BOX), float)
                p = psnr(s, o)
                if best is None or p > best[0]:
                    best = (p, box)
    return best


def main():
    rows = {}
    for t in ('32', '6524'):
        d = Q / f'm81-g-crop-{t}/save1'
        src, out = Image.open(d / 'DSCF0001.JPG'), Image.open(d / 'DSCF0002.JPG')
        src.draft('L', (src.size[0] // 2, src.size[1] // 2))
        half = src.convert('L')
        scale = src.size[0] / half.size[0] if half.size[0] else 1
        ex = out.getexif().get_ifd(0x8769)
        p, box = locate(half, out)
        # the same comparison with the window's center fixed at the source center, width varied (the chart's grid
        # repeats, so a free search can lock onto a shifted window of similar PSNR)
        o = np.asarray(out.convert('L').resize((out.size[0] // 4, out.size[1] // 4), Image.BOX), float)
        centered = None
        for w in range(out.size[0] // 2, half.size[0] + 1, 8):
            h = round(w * out.size[1] / out.size[0])
            if h > half.size[1]:
                break
            b = (half.size[0] // 2 - w // 2, half.size[1] // 2 - h // 2, half.size[0] // 2 - w // 2 + w, half.size[1] // 2 - h // 2 + h)
            q = psnr(np.asarray(half.crop(b).resize(o.shape[::-1], Image.BOX), float), o)
            if centered is None or q > centered[0]:
                centered = (q, [v * 2 for v in b])
        box = [round(v * (Image.open(d / 'DSCF0001.JPG').size[0] / half.size[0])) for v in box]
        full = Image.open(d / 'DSCF0001.JPG').size
        rows[t] = dict(source=list(full), output=list(out.size), exif=[ex.get(0xa002), ex.get(0xa003)], window=box,
                       window_center=[(box[0] + box[2]) / 2, (box[1] + box[3]) / 2], source_center=[full[0] / 2, full[1] / 2],
                       psnr=round(p, 2), centered_window=centered[1], centered_psnr=round(centered[0], 2))
        print(t, rows[t])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
