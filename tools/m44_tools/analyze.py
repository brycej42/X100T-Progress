# SPDX-License-Identifier: GPL-2.0-or-later
"""M44 analysis of reports/m44_tools/runs.py on the reference chart (src/x100t_dev/test_chart.py). Read only.

Each effect run is decoded and compared, region by region, with its matching OFF run:
- gray steps: mean change and noise SD per step (shadows, midtones, highlights);
- color patches: change in luma, chroma magnitude and hue angle (JFIF YCbCr) per patch;
- gratings: preserved modulation per period;
- highlight discs: mean luma and chroma change in rings around each disc, on dark and mid-gray ground;
- the hard edges: change beside the white/black boundary;
- clipping (0 and 255 per RGB channel), global luma SD, chroma change, pass time, pitch, metadata.
The OFF run is also checked against the chart itself (the encoder's view of the plane). Writes
reports/m44-prov/effects.json and crops in reports/m44-prov/images/.

Usage: python reports/m44_tools/analyze.py"""
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from x100t_dev import test_chart as T  # noqa: E402
from m43_tools.runs import SIZES  # noqa: E402

RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m44-prov'
TICKS_PER_SECOND = 12_000_000
B = T.BAND
DISCS = ((300, 2450, 8), (650, 2450, 24), (1100, 2450, 60), (1800, 2550, 120))


def load(name):
    d = RUNS / name
    j = json.loads((d / 'run.json').read_text())
    data = sorted(d.glob('*.JPG'))[0].read_bytes()
    return j, data, np.asarray(Image.open(io.BytesIO(data)).convert('YCbCr')).astype(np.float64)


def state(j):
    s = j['shots'][0] if j.get('shots') else {}
    st = s.get('state') or {}
    return dict(fsim=(s.get('modes') or {}).get('fsim'),
                **{k: st.get(k) for k in ('strength', 'size', 'halo', 'halo_color', 'halo_used_color', 'effect', 'blue', 'entered',
                                          'skipped', 'grain_ok', 'chrome_pairs', 'halo_lit', 'pitch', 'last_seed', 'lease_status')},
                begin=[(b.get('width'), b.get('height'), b.get('plane'), b.get('encoded')) for b in (st.get('log') or [])])


def chroma(cb, cr):
    return np.hypot(cb - 128, cr - 128), np.degrees(np.arctan2(cr - 128, cb - 128))


def regions(a, b):
    """a = effect run, b = OFF run, both full 4896 x 3264 YCbCr."""
    d = a - b
    out = dict(gray_steps=[], patches=[], gratings=[], discs=[], edges=[])
    step_w = T.WIDTH // 16
    for k in range(16):
        sl = (slice(60, B - 60), slice(k * step_w + 40, (k + 1) * step_w - 40))
        out['gray_steps'].append(dict(level=min(255, k * 17), mean_change=round(float(d[sl][..., 0].mean()), 3),
                                      noise_sd=round(float(d[sl][..., 0].std()), 3),
                                      chroma_change=round(float(np.abs(d[sl][..., 1:]).mean()), 3)))
    pw = T.WIDTH // len(T.PATCHES)
    for k, (name, _) in enumerate(T.PATCHES):
        sl = (slice(2 * B + 60, 3 * B - 60), slice(k * pw + 30, (k + 1) * pw - 30))
        ca, ha = chroma(a[sl][..., 1].mean(), a[sl][..., 2].mean())
        cb, hb = chroma(b[sl][..., 1].mean(), b[sl][..., 2].mean())
        out['patches'].append(dict(patch=name, luma_change=round(float(d[sl][..., 0].mean()), 2),
                                   chroma_off=round(float(cb), 2), chroma_change=round(float(ca - cb), 2),
                                   hue_change_degrees=round(float((ha - hb + 180) % 360 - 180), 2)))
    gw = T.WIDTH // 7
    for k, period in enumerate((2, 4, 8, 16, 32, 64)):
        sl = (slice(3 * B + 60, 4 * B - 60), slice(k * gw + 60, (k + 1) * gw - 60))
        out['gratings'].append(dict(period=period, modulation_off=round(float(b[sl][..., 0].std()), 2),
                                    modulation_run=round(float(a[sl][..., 0].std()), 2)))
    yy, xx = np.mgrid[0:T.HEIGHT, 0:T.WIDTH]
    for ground, offset in (('dark', 0), ('mid', T.WIDTH // 2)):
        for cx, cy, radius in DISCS:
            # Window around the disc, clipped to its own half of the chart and to the bottom band.
            rows = slice(max(4 * B, cy - 500), min(T.HEIGHT, cy + 500))
            cols = slice(max(offset, offset + cx - 500), min(offset + T.WIDTH // 2, offset + cx + 500))
            r = np.hypot(yy[rows, cols] - cy, xx[rows, cols] - offset - cx)
            dd = d[rows, cols]
            rings = []
            for lo, hi in ((0, radius), (radius + 4, radius + 40), (radius + 40, radius + 120), (radius + 120, radius + 300)):
                m = (r >= lo) & (r < hi)
                rings.append(dict(ring=[lo, hi], luma_change=round(float(dd[m][:, 0].mean()), 3),
                                  cb_change=round(float(dd[m][:, 1].mean()), 3), cr_change=round(float(dd[m][:, 2].mean()), 3)))
            out['discs'].append(dict(ground=ground, radius=radius, rings=rings))
        for side, cols in (('white side', slice(offset + 1100, offset + 1195)), ('black side', slice(offset + 1205, offset + 1300))):
            sl = (slice(2950, 3200), cols)
            out['edges'].append(dict(ground=ground, side=side, luma_change=round(float(d[sl][..., 0].mean()), 3)))
    return out


def rgb_clip(data):
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'))
    return [round(float((rgb == v).mean()), 5) for v in (0, 255)]


def compare(run, reference, full=True):
    j, data, a = load(run)
    rj, rdata, b = load(reference)
    row = dict(run=run, reference=reference, state=state(j), reference_state=state(rj),
               size=list(a.shape[1::-1]), reference_size=list(b.shape[1::-1]),
               pixel_sha256=hashlib.sha256(np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).tobytes()).hexdigest(),
               runtime=(j.get('runtime') or {}).get('code_buffer_commit', {}).get('sha256'),
               pass_emulated_seconds=[round((p['end_ticks'] - p['start_ticks']) / TICKS_PER_SECOND, 3) for p in j.get('passes') or []],
               reference_pass_emulated_seconds=[round((p['end_ticks'] - p['start_ticks']) / TICKS_PER_SECOND, 3) for p in rj.get('passes') or []])
    if a.shape != b.shape:
        row['comparable'] = False
        return row, None
    d = a - b
    row.update(comparable=True, identical=bool((d == 0).all()), luma_diff_sd=round(float(d[..., 0].std()), 3),
               mean_luma_change=round(float(d[..., 0].mean()), 3), chroma_mean_abs=round(float(np.abs(d[..., 1:]).mean()), 3),
               clipped_rgb=dict(run=rgb_clip(data), reference=rgb_clip(rdata)))
    if full and a.shape[:2] == (T.HEIGHT, T.WIDTH):
        row['regions'] = regions(a, b)
    return row, (a, d)


def chart_fidelity():
    """The OFF run against the chart it was given: does the encoder see what the plane holds?"""
    _, _, a = load('m44-chart-off')
    y, cb, cr = T.chart()
    ref = np.stack([y, np.repeat(cb[:, 0::2], 2, axis=1), np.repeat(cr[:, 0::2], 2, axis=1)], -1).astype(np.float64)
    d = a - ref
    return dict(luma_mean_abs=round(float(np.abs(d[..., 0]).mean()), 3), chroma_mean_abs=round(float(np.abs(d[..., 1:]).mean()), 3),
                luma_max_abs_flat_patches=round(float(np.abs(d[2 * B + 60:3 * B - 60, 60:T.WIDTH - 60, 0]).max()), 1),
                chart_sha256=T.digest())


def crop(name, arrays, y0, x0, size=320):
    tiles = []
    for a in arrays:
        tiles.append(np.asarray(Image.fromarray(a[y0:y0 + size, x0:x0 + size].clip(0, 255).astype(np.uint8), 'YCbCr').convert('RGB')))
    Image.fromarray(np.concatenate(tiles, axis=1)).save(PROV / 'images' / f'{name}.png')


def exists(name):
    return (RUNS / name / 'run.json').exists() and any((RUNS / name).glob('*.JPG'))


def main():
    (PROV / 'images').mkdir(parents=True, exist_ok=True)
    report = dict(chart_sha256=T.digest(), rows=[])
    if exists('m44-chart-off'):
        report['chart_fidelity'] = chart_fidelity()
    pairs = [('m44-chart-off-repeat', 'm44-chart-off')]
    pairs += [(f'm44-{n}', 'm44-chart-off') for n in ('grain-weak', 'grain-strong', 'grain-strong-large', 'halo-weak-warm', 'halo-medium-warm',
                                                       'halo-strong-warm', 'halo-strong-red', 'halo-strong-neutral', 'chrome-weak', 'chrome-strong',
                                                       'chrome-blue-weak', 'chrome-blue-strong', 'chrome-both-strong', 'all',
                                                       'grain-runtime-seed-a', 'recall-c2', 'recall-c3', 'restart-shot')]
    pairs += [('m44-grain-runtime-seed-b', 'm44-grain-runtime-seed-a'), ('m44-restart-shot', 'm44-all'), ('m44-raw-all', 'm44-raw-off')]
    pairs += [(f'm44-size-{s}-all', f'm44-size-{s}-off') for s in SIZES]
    images = {}
    for run, ref in pairs:
        if not (exists(run) and exists(ref)):
            report['rows'].append(dict(run=run, reference=ref, missing=True))
            continue
        row, arrays = compare(run, ref, full=not run.startswith('m44-size-'))
        report['rows'].append(row)
        if arrays is not None and ref == 'm44-chart-off':
            images[run] = arrays[0]
            images.setdefault(ref, load(ref)[2])
    (PROV / 'effects.json').write_text(json.dumps(report, indent=1))
    groups = {'halation-dark-disc': (['m44-chart-off', 'm44-halo-weak-warm', 'm44-halo-medium-warm', 'm44-halo-strong-warm', 'm44-halo-strong-red',
                                      'm44-halo-strong-neutral'], 2290, 940),
              'chrome-patches': (['m44-chart-off', 'm44-chrome-weak', 'm44-chrome-strong', 'm44-chrome-blue-strong', 'm44-chrome-both-strong'], 1200, 0),
              'grain-gray-steps': (['m44-chart-off', 'm44-grain-weak', 'm44-grain-strong', 'm44-grain-strong-large'], 100, 2300),
              'all-effects-skin': (['m44-chart-off', 'm44-all'], 1200, 3500)}
    for name, (runs, y0, x0) in groups.items():
        present = [images[r] for r in runs if r in images]
        if len(present) == len(runs):
            crop(name, present, y0, x0)
    for r in report['rows']:
        print({k: r.get(k) for k in ('run', 'missing', 'identical', 'luma_diff_sd', 'mean_luma_change', 'chroma_mean_abs')})


if __name__ == '__main__':
    main()
