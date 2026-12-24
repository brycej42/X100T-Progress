# SPDX-License-Identifier: GPL-2.0-or-later
"""M79 native VIGNETTE measurements (X100T_M79_NATIVE_VIGNETTE.md), from the approved runs of vignette_runs.py.

    python reports/m79_tools/vignette_measure.py OUT.json

For each graded run and its OFF partner (same scene, same keys but the grade): the JPEG's size; the falloff in linear
light (sRGB decode of luma, a stand-in for the encoder's gamma) of the four 64 x 64 corners and the 128 x 128 center,
each as EV against the same pixels of the OFF frame; the spread of the four corners (symmetry about the saved center);
the largest step between neighboring radial bands of the ratio map (residual rings); and the mean Cb/Cr change in
the corners (color shift). The settings and the pass's own report come from each run's peek (live value 22, the
file's current set and values_count, x100t_fx_vignette)."""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
M78_EV = {'weak': 0.30, 'medium': 0.60, 'strong': 0.86}


def linear(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def ycc(path):
    image = Image.open(io.BytesIO(path.read_bytes()))
    image.draft(None, None)
    return np.asarray(image.convert('YCbCr'), np.float64), image.size


def peek(run):
    data = json.loads((RUNS / run / 'run.json').read_text())
    p = data.get('peek') or {}
    values = bytes.fromhex(p.get('0x5f2c00', '')) if p.get('0x5f2c00') else b''
    file = bytes.fromhex(p.get('0x5f0c00', '')) if p.get('0x5f0c00') else b''
    report = next((bytes.fromhex(v) for k, v in p.items() if k not in ('0x5f2c00', '0x5f0c00')), b'')
    out = dict(failure=data.get('failure'))
    if len(values) >= 92:
        out['live_vignette'] = struct.unpack_from('<I', values, 88)[0]
    if len(file) >= 512:
        out['file_values_count'] = struct.unpack_from('<I', file, 24)[0]
        out['file_current_vignette'] = file[36 + 52 * 7 + 22]
        out['file_sets_vignette'] = [file[36 + 52 * i + 22] for i in range(8)]
    if len(report) >= 16:
        status, grade, window, passes = struct.unpack('<4I', report[:16])
        out['pass'] = dict(status=status, grade=grade, window=[window & 0xffff, window >> 16], passes=passes)
    return out


def compare(on, off):
    a, size = ycc(on)
    b, size_b = ycc(off)
    if size != size_b:
        return dict(size=list(size), off_size=list(size_b), error='sizes differ')
    h, w = a.shape[:2]
    la, lb = linear(a[..., 0]), linear(b[..., 0])
    ok = lb > 2e-3          # pixels the OFF frame leaves too dark to measure (the chart's black edge) are skipped
    ratio = np.where(ok, la / np.where(ok, lb, 1), np.nan)
    c = 64
    corners = {'tl': ratio[:c, :c], 'tr': ratio[:c, -c:], 'bl': ratio[-c:, :c], 'br': ratio[-c:, -c:]}
    center = ratio[h // 2 - 64:h // 2 + 64, w // 2 - 64:w // 2 + 64]
    ev = {k: float(np.log2(np.nanmean(v))) if np.isfinite(v).any() else None for k, v in corners.items()}
    center_ev = float(np.log2(np.nanmean(center)))
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - (w - 1) / 2) / ((w - 1) / 2), (yy - (h - 1) / 2) / ((h - 1) / 2)) / np.sqrt(2)
    bands = [float(np.nanmean(ratio[(r >= i / 64) & (r < (i + 1) / 64)])) for i in range(64)]
    outer = ratio[(r >= 0.9) & np.isfinite(ratio)]
    outer_ev = float(np.log2(np.mean(outer))) if outer.size else None
    valid = [b for b in bands if np.isfinite(b)]
    steps = np.diff(np.log2(np.array(valid)))
    smooth = np.convolve(steps, np.ones(5) / 5, mode='same')
    cshift = {k: [float(np.mean(a[s][..., j] - b[s][..., j])) for j in (1, 2)]
              for k, s in {'tl': np.s_[:c, :c], 'br': np.s_[-c:, -c:]}.items()}
    flat_identical = bool(np.array_equal(a, b))
    measured = [v for v in ev.values() if v is not None]
    return dict(size=list(size), corner_ev=ev, center_ev=center_ev,
                falloff_ev=center_ev - float(np.mean(measured)) if len(measured) == 4 else None,
                outer_falloff_ev=center_ev - outer_ev if outer_ev is not None else None,
                band_ev=[float(np.log2(b)) if np.isfinite(b) else None for b in bands[::4]],
                corner_spread_ev=float(max(measured) - min(measured)) if len(measured) == 4 else None,
                largest_band_residual_ev=float(np.max(np.abs(steps - smooth))), corner_chroma_shift=cshift,
                identical_to_off=flat_identical)


def main(out):
    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith('m79-v-') and (p / 'run.json').exists())
    result = {}
    for run in runs:
        entry = dict(peek=peek(run))
        jpegs = sorted((RUNS / run).glob('*.JPG'))
        entry['jpegs'] = {j.name: j.stat().st_size for j in jpegs}
        grade = next((g for g in ('weak', 'medium', 'strong') if run.endswith('-' + g)), None)
        if grade and jpegs:
            partner = run[:-len(grade)] + 'off'
            pj = sorted((RUNS / partner).glob('*.JPG')) if (RUNS / partner).is_dir() else []
            if pj:
                entry['vs_off'] = compare(jpegs[0], pj[0])
                entry['vs_off']['partner'] = partner
                entry['vs_off']['m78_falloff_ev'] = M78_EV[grade]
        result[run] = entry
    if 'm79-v-recipe-save' in result:           # the recipe SAVE RECIPE wrote, read from the run's card
        from fujimod._native.emulator import CardMedium
        card = CardMedium.restored((RUNS / 'm79-v-recipe-save/card.bin').read_bytes())
        result['m79-v-recipe-save']['saved_recipe'] = json.loads(bytes(card.read('/FUJIMOD/RECIPES/REC00001.JSN')))
    Path(out).write_text(json.dumps(result, indent=1) + '\n')
    for run, e in result.items():
        v = e.get('vs_off', {})
        print(run, e['peek'].get('live_vignette'), e['peek'].get('pass'), e['jpegs'],
              *(v.get(k) if not isinstance(v.get(k), float) else round(v[k], 3) for k in ('falloff_ev', 'outer_falloff_ev', 'corner_spread_ev', 'largest_band_residual_ev')))


if __name__ == '__main__':
    main(sys.argv[1])
