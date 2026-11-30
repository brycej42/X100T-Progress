# SPDX-License-Identifier: GPL-2.0-or-later
"""M43 analysis of the runs in reports/m43_tools/runs.py. Read only: decodes each run's JPEG and reads its run.json.

Writes:
- reports/m43-prov/image_planes.json: one row per IMAGE SIZE run (requested size, JPEG size, the still-pass
  descriptor stock handed to the begin seam, encoder capacity and bound, plane hash, EXIF color space, runtime identity);
- reports/m43-prov/grain.json: grain and film comparisons against the matching grain-OFF run (luma and chroma
  differences, noise amplitude, mean luminance change, clipping, spatial and row uniformity, grain size,
  repeatability, pass time, metadata);
- reports/m43-prov/images/*.png: center crops and amplified luma differences.

Usage: python reports/m43_tools/analyze.py"""
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'reports/m43_tools')]
from runs import SIZES  # noqa: E402

RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m43-prov'
CROP = 256
TICKS_PER_SECOND = 12_000_000  # src/x100t_dev/first_start.py


def load(name):
    d = RUNS / name
    j = json.loads((d / 'run.json').read_text())
    jpegs = sorted(d.glob('*.JPG'))
    data = jpegs[0].read_bytes() if jpegs else None
    return d, j, data


def exif(data):
    image = Image.open(io.BytesIO(data))
    e = image.getexif()
    ifd = e.get_ifd(0x8769)
    return {'%#06x' % k: (v.hex() if isinstance(v, bytes) and len(v) < 64 else (len(v) if isinstance(v, bytes) else str(v)))
            for k, v in list(e.items()) + list(ifd.items()) if k != 0x8769}


def ycc(data):
    return np.asarray(Image.open(io.BytesIO(data)).convert('YCbCr')).astype(np.float64)


def shot_info(j):
    s = j['shots'][0] if j.get('shots') else {}
    state = s.get('state') or {}
    return dict(fsim=(s.get('modes') or {}).get('fsim'), plane_sha256=s.get('plane'), encode=s.get('encode'),
                begin_log=state.get('log'), pass_state={k: state.get(k) for k in ('strength', 'size', 'entered', 'exited',
                                                                                  'skipped', 'runs', 'grain_ok', 'last_seed', 'repeats')},
                passes=j.get('passes'))


def plane_rows():
    rows = []
    for k, label in enumerate(SIZES):
        name = 'm43-size-' + label
        if (RUNS / (name + '-rerun3') / 'run.json').exists():
            # S 3:2: the first three attempts crashed at the code-buffer end (X100T_M43_NATIVE_GRAIN.md); rerun3
            # ran with the corrected gate.
            name += '-rerun3'
        if not (RUNS / name / 'run.json').exists():
            rows.append(dict(run=name, missing=True))
            continue
        d, j, data = load(name)
        info = shot_info(j)
        ui = bytes.fromhex(j['ui_settings'])
        image = Image.open(io.BytesIO(data)) if data else None
        begin = [b for b in (info['begin_log'] or []) if b.get('encoded') != 1920]
        rows.append(dict(
            run=name, requested=dict(size=label.split('-')[0], aspect=label.split('-')[1].replace('x', ':'), picker_index=k),
            failure=j.get('failure'), jpeg=dict(width=image.size[0], height=image.size[1], bytes=len(data),
                                                exif_color_space=Image.open(io.BytesIO(data)).getexif().get_ifd(0x8769).get(0xa001)) if image else None,
            descriptor_at_begin=begin, pass_entered=info['pass_state'].get('entered'),
            encode=info['encode'], plane_sha256=info['plane_sha256'], fsim=info['fsim'],
            ui_input_settings_word_0x64=int.from_bytes(ui[0x64:0x68], 'little'),
            runtime=j.get('runtime')))
    return rows


def compare(name, reference):
    d, j, data = load(name)
    _, rj, rdata = load(reference)
    a, b = ycc(data), ycc(rdata)
    out = dict(run=name, reference=reference, fsim=shot_info(j)['fsim'], reference_fsim=shot_info(rj)['fsim'],
               pass_state=shot_info(j)['pass_state'], reference_pass_state=shot_info(rj)['pass_state'],
               size=list(a.shape[1::-1]), reference_size=list(b.shape[1::-1]),
               pixel_sha256=hashlib.sha256(np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).tobytes()).hexdigest())
    if a.shape != b.shape:
        out['comparable'] = False
        return out
    diff = a - b
    luma = diff[..., 0]
    rows = luma.std(axis=1)
    h, w = luma.shape
    tiles = [luma[r * h // 4:(r + 1) * h // 4, c * w // 4:(c + 1) * w // 4].std() for r in range(4) for c in range(4)]
    lag = lambda x, axis: float(np.corrcoef(np.take(x, range(0, x.shape[axis] - 1), axis).ravel(),
                                            np.take(x, range(1, x.shape[axis]), axis).ravel())[0, 1])
    sample = luma[h // 2 - 512:h // 2 + 512, w // 2 - 512:w // 2 + 512]
    rgb_a = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'))
    rgb_b = np.asarray(Image.open(io.BytesIO(rdata)).convert('RGB'))
    out.update(
        comparable=True,
        identical=bool((diff == 0).all()),
        luma_mean_abs=round(float(np.abs(luma).mean()), 3), luma_diff_sd=round(float(luma.std()), 3),
        mean_luma_change=round(float(luma.mean()), 3),
        chroma_mean_abs=[round(float(np.abs(diff[..., c]).mean()), 3) for c in (1, 2)],
        chroma_mean_change=[round(float(diff[..., c].mean()), 3) for c in (1, 2)],
        clipped_fraction=dict(run=[round(float((rgb_a == v).any(-1).mean()), 5) for v in (0, 255)],
                              reference=[round(float((rgb_b == v).any(-1).mean()), 5) for v in (0, 255)]),
        tile_sd=dict(min=round(min(tiles), 3), max=round(max(tiles), 3)),
        row_sd_jump=round(float(np.abs(np.diff(rows)).max() / (rows.mean() or 1)), 3),
        lag1_correlation=dict(horizontal=round(lag(sample, 1), 3), vertical=round(lag(sample, 0), 3)) if sample.std() else None,
        exif_changed=sorted(k for k, v in exif(data).items() if exif(rdata).get(k) != v),
        # Emulated time between the pass's begin and end, in the board's virtual ticks (first_start.TICKS_PER_SECOND).
        pass_emulated_seconds=[round((p['end_ticks'] - p['start_ticks']) / TICKS_PER_SECOND, 3) for p in (j.get('passes') or [])],
        reference_pass_emulated_seconds=[round((p['end_ticks'] - p['start_ticks']) / TICKS_PER_SECOND, 3) for p in (rj.get('passes') or [])])
    return out, rgb_a, rgb_b, luma


def crops(label, pairs):
    PROV.joinpath('images').mkdir(parents=True, exist_ok=True)
    tiles = []
    for name, rgb, luma in pairs:
        h, w = rgb.shape[:2]
        y, x = h // 2 - CROP // 2, w // 2 - CROP // 2
        tiles.append(rgb[y:y + CROP, x:x + CROP])
        if luma is not None:
            amp = np.clip(128 + 8 * luma[y:y + CROP, x:x + CROP], 0, 255).astype(np.uint8)
            tiles.append(np.repeat(amp[..., None], 3, axis=2))
    Image.fromarray(np.concatenate(tiles, axis=1)).save(PROV / 'images' / f'{label}.png')


def main():
    planes = plane_rows()
    (PROV / 'image_planes.json').write_text(json.dumps(planes, indent=1))
    grain, images = [], {}
    pairs = [('m43-size-L-3x2-repeat', 'm43-size-L-3x2'),
             ('m43-grain-weak-small', 'm43-size-L-3x2'), ('m43-grain-strong-small', 'm43-size-L-3x2'),
             ('m43-grain-strong-large', 'm43-size-L-3x2'), ('m43-grain-strong-small-repeat', 'm43-grain-strong-small'),
             ('m43-grain-strong-M-16x9', 'm43-size-M-16x9'), ('m43-grain-strong-S-1x1', 'm43-size-S-1x1'),
             ('m43-film-velvia', 'm43-size-L-3x2'), ('m43-film-astia', 'm43-size-L-3x2'), ('m43-film-velvia', 'm43-film-astia'),
             ('m43-film-eterna', 'm43-size-L-3x2'), ('m43-film-eterna-strong', 'm43-film-eterna'),
             ('m43-film-acros', 'm43-size-L-3x2'), ('m43-film-acros-strong', 'm43-film-acros'),
             ('m43-film-card24', 'm43-film-eterna-cards'), ('m43-film-card24-strong', 'm43-film-card24'),
             ('m43-recall-c1', 'm43-film-velvia'),
             ('m43-recall-c1', 'm43-size-L-3x2'), ('m43-restart-shot', 'm43-size-L-3x2'), ('m43-restart-shot', 'm43-grain-strong-large')]
    for run, ref in pairs:
        if not all((RUNS / n / 'run.json').exists() and any((RUNS / n).glob('*.JPG')) for n in (run, ref)):
            grain.append(dict(run=run, reference=ref, missing=True))
            continue
        result = compare(run, ref)
        if isinstance(result, dict):
            grain.append(result)
            continue
        row, rgb, rgb_ref, luma = result
        grain.append(row)
        images.setdefault(ref, (ref, rgb_ref, None))
        images[run + '|' + ref] = (run, rgb, luma)
    (PROV / 'grain.json').write_text(json.dumps(grain, indent=1))
    for label, names in (('grain-L-3x2', ['m43-size-L-3x2', 'm43-grain-weak-small|m43-size-L-3x2', 'm43-grain-strong-small|m43-size-L-3x2',
                                           'm43-grain-strong-large|m43-size-L-3x2']),
                         ('films-off', ['m43-size-L-3x2', 'm43-film-velvia|m43-size-L-3x2', 'm43-film-astia|m43-size-L-3x2',
                                        'm43-film-eterna|m43-size-L-3x2', 'm43-film-acros|m43-size-L-3x2']),
                         ('films-strong', ['m43-film-eterna-strong|m43-film-eterna', 'm43-film-acros-strong|m43-film-acros',
                                           'm43-film-card24-strong|m43-film-card24'])):
        present = [images[n] for n in names if n in images]
        if present:
            crops(label, present)
    for r in grain:
        print({k: r.get(k) for k in ('run', 'reference', 'missing', 'identical', 'luma_diff_sd', 'mean_luma_change', 'chroma_mean_abs', 'fsim', 'reference_fsim')})


if __name__ == '__main__':
    main()
