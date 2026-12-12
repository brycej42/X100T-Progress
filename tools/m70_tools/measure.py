# SPDX-License-Identifier: GPL-2.0-or-later
"""M70: measurements on sensor-scene captures (X100T_M70_PHOTOGRAPHIC_TEST_SUITE.md).

    python reports/m70_tools/measure.py SCENES_JSON OUT.json RUN_DIR [RUN_DIR ...]

The capture's frame maps the 720 x 480 scene onto the 4896 x 3264 JPEG by a uniform scale of 6.8 (checked by eye on
m70-t-hl+0: band and patch boundaries fall at the scaled scene boundaries). Every region is sampled with a 15 % inset
on each side so edges, defocus and demosaic transitions stay out. The scene a run used comes from its name
(m70-t-nat-* = m70-nature, m70-t-* = m70-tone, m70-n-det-* = m70-detail, m70-n-* = m70-noise). Read only.

Per scene:
  m70-tone    full-ramp curve (64 bins of input code -> output mean R,G,B), shadow and highlight ramps (32 bins), the
              21 steps (mean R,G,B; std), clipped fraction (any channel >= 254), patch means and CIE L*a*b* (sRGB D65)
  m70-nature  sky, foliage, gray card, white bar and skin disc means and std
  m70-noise   per cell: luma std (Rec.709 Y), chroma std (Cb, Cr), speckle count (pixels > 4 sigma from the cell median)
  m70-detail  grating Michelson contrast per period, low-contrast amplitude per cell, 10-90 % edge width (px)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCALE = 6.8


def lab(rgb):
    c = np.asarray(rgb, float) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = m @ lin / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return [round(float(116 * f[1] - 16), 2), round(float(500 * (f[0] - f[1])), 2), round(float(200 * (f[1] - f[2])), 2)]


def region(img, y0, y1, x0, x1, inset=0.15):
    dy, dx = (y1 - y0) * inset, (x1 - x0) * inset
    a, b = int((y0 + dy) * SCALE), int((y1 - dy) * SCALE)
    c, d = int((x0 + dx) * SCALE), int((x1 - dx) * SCALE)
    return img[a:b, c:d].astype(np.float64)


def stats(px):
    p = px.reshape(-1, 3)
    return dict(mean=[round(float(v), 2) for v in p.mean(0)], std=[round(float(v), 2) for v in p.std(0)],
                clipped=round(float((p.max(1) >= 254).mean()), 4), crushed=round(float((p.max(1) <= 1).mean()), 4))


def ycc(px):
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return y, (b - y) / 1.8556, (r - y) / 1.5748


def ramp(img, y0, y1, lo, hi, bins):
    """Mean output per input-code bin along a horizontal ramp (x 0..720 -> code lo..hi), rows inset 15 %."""
    dy = (y1 - y0) * 0.15
    band = img[int((y0 + dy) * SCALE):int((y1 - dy) * SCALE)].astype(np.float64)
    cols = band.mean(0)
    x = (np.arange(cols.shape[0]) + 0.5) / SCALE
    code = lo + (hi - lo) * x / 720
    edges = np.linspace(lo, hi, bins + 1)
    out = []
    for i in range(bins):
        m = (code >= edges[i]) & (code < edges[i + 1])
        if m.sum():
            out.append([round(float((edges[i] + edges[i + 1]) / 2), 2)] + [round(float(v), 2) for v in cols[m].mean(0)])
    return out


def tone(img, layout):
    r = dict(ramp=ramp(img, 0, 80, 0, 255, 64), shadow_ramp=ramp(img, 80, 160, 0, 64, 32),
             highlight_ramp=ramp(img, 160, 240, 191, 255, 32))
    steps = []
    for i, s in enumerate(np.linspace(0, 255, 21)):
        st = stats(region(img, 240, 320, i * 720 // 21, (i + 1) * 720 // 21))
        steps.append(dict(input=round(float(s), 2), **st))
    r['steps'] = steps
    patches = []
    for i, name in enumerate(layout['patches']):
        row, col = divmod(i, 9)
        st = stats(region(img, 320 + row * 80, 400 + row * 80, col * 80, (col + 1) * 80))
        patches.append(dict(name=name, lab=lab(st['mean']), **st))
    r['patches'] = patches
    r['clipped_whole'] = round(float((img.max(2) >= 254).mean()), 4)
    return r


def nature(img, layout):
    reg = layout['regions']
    out = dict(sky=stats(region(img, 0, 200, 0, 720)), foliage=stats(region(img, 200, 480, 0, 300)))
    y0, y1, x0, x1 = reg['gray card']
    out['gray card'] = stats(region(img, y0, y1, x0, x1))
    y0, y1, x0, x1 = reg['white bar']
    out['white bar'] = stats(region(img, y0, y1, x0, x1))
    cx, cy, rr = reg['skin disc']
    out['skin disc'] = stats(region(img, cy - rr * 0.6, cy + rr * 0.6, cx - rr * 0.6, cx + rr * 0.6, inset=0))
    for k in ('gray card', 'white bar', 'skin disc'):
        out[k]['lab'] = lab(out[k]['mean'])
    return out


def noise(img, layout):
    out = {}
    for name, (y0, y1) in layout['rows'].items():
        cells = []
        for x0, x1 in layout['columns']:
            px = region(img, y0, y1, x0, x1)
            y, cb, cr = ycc(px)
            med = np.median(y)
            sig = 1.4826 * np.median(np.abs(y - med)) + 1e-6
            cells.append(dict(mean=[round(float(v), 2) for v in px.reshape(-1, 3).mean(0)], luma_std=round(float(y.std()), 3),
                              cb_std=round(float(cb.std()), 3), cr_std=round(float(cr.std()), 3),
                              speckles=int((np.abs(y - med) > max(4 * sig, 12)).sum())))
        out[name] = cells
    return out


def detail(img, layout):
    out = dict(gratings=[], low_contrast=[], edges={})
    for i, period in enumerate((2, 3, 4, 6, 8, 16)):
        y, _, _ = ycc(region(img, 160, 320, i * 120, i * 120 + 120))
        prof = y.mean(0)
        hi, lo = np.percentile(prof, 95), np.percentile(prof, 5)
        out['gratings'].append(dict(period_px=period, michelson=round(float((hi - lo) / (hi + lo + 1e-6)), 4)))
    for i, amp in enumerate((2, 4, 8, 16)):
        y, _, _ = ycc(region(img, 320, 480, i * 180, i * 180 + 180))
        out['low_contrast'].append(dict(amplitude=amp, luma_std=round(float(y.std()), 3)))
    # vertical edge at scene x = 120 in rows 0..160
    y, _, _ = ycc(img[int(30 * SCALE):int(130 * SCALE), int(60 * SCALE):int(180 * SCALE)].astype(np.float64))
    prof = y.mean(0)
    lo, hi = prof[:40].mean(), prof[-40:].mean()
    t10, t90 = lo + 0.1 * (hi - lo), lo + 0.9 * (hi - lo)
    out['edges']['vertical_10_90_px'] = int(np.argmax(prof >= t90) - np.argmax(prof >= t10))
    out['edges']['vertical_levels'] = [round(float(lo), 2), round(float(hi), 2)]
    out['edges']['overshoot'] = round(float(prof.max() - hi), 2)
    out['edges']['undershoot'] = round(float(lo - prof.min()), 2)
    return out


def scene_of(name):
    if name.startswith('m70-t-nat-') or name.startswith('m70-f-nature-'):
        return 'm70-nature'
    if name.startswith(('m70-t-', 'm70-t5-', 'm70-i-')) or name.startswith('m70-f-'):
        return 'm70-tone'
    if name.startswith('m70-n-det-'):
        return 'm70-detail'
    if name.startswith('m70-n-'):
        return 'm70-noise'
    raise ValueError(name)


def measure(run, scenes):
    run = Path(run)
    jpgs = sorted(run.glob('save*/DSCF*.JPG'))
    if not jpgs:
        return dict(run=run.name, error='no JPEG')
    img = np.asarray(Image.open(jpgs[-1]).convert('RGB'))
    rep = json.loads((run / 'report.json').read_text())
    sc = scene_of(run.name)
    fn = dict(**{'m70-tone': tone, 'm70-nature': nature, 'm70-noise': noise, 'm70-detail': detail})[sc]
    import hashlib
    return dict(run=run.name, scene=sc, jpeg=str(jpgs[-1].relative_to(run)),
                jpeg_sha256=hashlib.sha256(jpgs[-1].read_bytes()).hexdigest(), size=list(img.shape[1::-1]),
                peeks={p['address']: int.from_bytes(bytes.fromhex(p['bytes']), 'little') for p in rep.get('peeks') or []},
                result=fn(img, scenes[sc]['layout']))


if __name__ == '__main__':
    scenes = json.loads(Path(sys.argv[1]).read_text())
    res = [measure(r, scenes) for r in sys.argv[3:]]
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1))
    print(len(res), 'runs measured')
