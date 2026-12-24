# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 3 (X100T_M86_RAW_CONVERSION.md): each conversion against its plain reference, pixel by pixel, decoded on
the host (PIL). Reference: m86-cv-G-off (ETERNA, no effect) for ETERNA runs, m86-cv-G-acros-off for ACROS runs; the
stock firmware's conversion (m86-cv-A-b10) against build 11's (m86-cv-A-b11) and the default against build 11 and the
framing plan. The grain layer (section 13): grain JPEG minus its reference, as signed luma, measured as standard
deviation and lag-1 correlation along rows and columns over the whole frame and per tone band of the reference
(luma 0-63, 64-127, 128-191, 192-255); lag 1 as the PRs measure it (a private upstream change: "Lag 1 of the grain alone (shot - OFF)").

    python reports/m86_tools/conv_pixels.py        (-> reports/m86-prov/conversion/pixels.json)
    python reports/m86_tools/conv_pixels.py m68    (-> reports/m86-prov/conversion/m68-reference.json: M68's scene
                                                     conversions, m60/qual68c/m68-r-*, against M86's on build 10)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402

Q = DEV.parents[2] / 'm59-experimental/m60/qual80'
PAIRS = {name: 'm86-cv-G-off' for name in (
    'grain', 'halation', 'chrome', 'blue', 'clarity', 'leaks', 'expired', 'borders', 'negative', 'stamp', 'vignette',
    'skin', 'every', 'every-skin', 'grain-ws', 'grain-wl', 'grain-ss', 'b11-off', 'b11-every')}
PAIRS = {f'm86-cv-G-{k}': v for k, v in PAIRS.items()}
PAIRS.update({'m86-cv-G-mono': 'm86-cv-G-acros-off', 'm86-cv-G-acros-grain': 'm86-cv-G-acros-off',
              'm86-cv-G-acros-grain-ss': 'm86-cv-G-acros-off', 'm86-cv-A-b11': 'm86-cv-A-b10',
              'm86-cv-F-off': 'm86-cv-G-off', 'm86-cv-F-every': 'm86-cv-G-every', 'm86-cv-G-b11-every': 'm86-cv-G-every',
              'm86-cv-G-every-skin': 'm86-cv-G-every'})
GRAIN = ('m86-cv-G-grain', 'm86-cv-G-grain-ws', 'm86-cv-G-grain-wl', 'm86-cv-G-grain-ss', 'm86-cv-G-acros-grain',
         'm86-cv-G-acros-grain-ss')


def converted(name):
    files = sorted(p for p in (Q / name).glob('**/*.JPG') if p.name != 'DSCF0001.JPG')
    return files[-1] if files else None


def luma(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def lag1(layer, axis):
    a = layer - layer.mean()
    if axis == 0:
        x, y = a[:, :-1], a[:, 1:]
    else:
        x, y = a[:-1, :], a[1:, :]
    return float((x * y).mean() / max(1e-9, (a * a).mean()))


def main():
    out = {}
    cache = {}

    def load(name):
        if name not in cache:
            path = converted(name)
            cache[name] = None if path is None else np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
        return cache[name]
    for name, ref in PAIRS.items():
        a, b = load(name), load(ref)
        if a is None or b is None:
            out[name] = dict(reference=ref, missing=True)
            continue
        if a.shape != b.shape:
            out[name] = dict(reference=ref, shape=[list(a.shape), list(b.shape)])
            continue
        d = np.abs(a - b)
        row = dict(reference=ref, changed=float((d.max(2) > 0).mean()), mean_abs=float(d.mean()), max_abs=float(d.max()),
                   equal=bool(d.max() == 0))
        if name in GRAIN:
            layer = luma(a) - luma(b)
            base = luma(b)
            row['grain'] = dict(std=float(layer.std()), lag1_rows=lag1(layer, 0), lag1_cols=lag1(layer, 1), bands={})
            for lo in (0, 64, 128, 192):
                m = (base >= lo) & (base < lo + 64)
                if m.sum() > 1000:
                    row['grain']['bands'][f'{lo}-{lo + 63}'] = dict(share=float(m.mean()), std=float(layer[m].std()))
        out[name] = row
    target = PROV / 'conversion' / 'pixels.json'
    target.write_bytes((json.dumps(out, indent=1) + '\n').encode())
    for k, v in out.items():
        print(k, json.dumps(v)[:300])


M68 = {'m68-r-off': 'm86-cv-G-off', 'm68-r-chrome-strong': 'm86-cv-G-chrome', 'm68-r-blue-strong': 'm86-cv-G-blue',
       'm68-r-negative': 'm86-cv-G-negative', 'm68-r-grain': 'm86-cv-G-grain', 'm68-r-acros': 'm86-cv-G-acros-off',
       'm68-r-mono': 'm86-cv-G-mono'}


def m68():
    import hashlib
    old_q = Q.parent / 'qual68c'
    out = {}
    for old, new in M68.items():
        old_files = sorted(p for p in (old_q / old).glob('**/*.JPG') if p.name != 'DSCF0001.JPG')
        a, b = (old_files[-1] if old_files else None), converted(new)
        if not a or not b:
            out[old] = dict(m86=new, missing=True)
            continue
        pa = np.asarray(Image.open(a).convert('RGB')).astype(int)
        pb = np.asarray(Image.open(b).convert('RGB')).astype(int)
        d = np.abs(pa - pb) if pa.shape == pb.shape else None
        out[old] = dict(m86=new, sha_m68=hashlib.sha256(a.read_bytes()).hexdigest(), sha_m86=hashlib.sha256(b.read_bytes()).hexdigest(),
                        pixels_equal=bool(d is not None and d.max() == 0), max_abs=None if d is None else int(d.max()))
    target = PROV / 'conversion' / 'm68-reference.json'
    target.write_bytes((json.dumps(out, indent=1) + '\n').encode())
    for k, v in out.items():
        print(k, v.get('m86'), v.get('pixels_equal'), v.get('max_abs'))


if __name__ == '__main__':
    m68() if sys.argv[1:] == ['m68'] else main()
