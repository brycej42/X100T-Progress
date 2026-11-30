# SPDX-License-Identifier: GPL-2.0-or-later
"""M45 analysis of reports/m45_tools/runs.py. Read only. Writes reports/m45-prov/results.json and comparison crops.

- seeds: decoded-pixel identity between runs, the seed and clock each pass logged;
- raw: RAF parts (CFA data, CFA header, preview) and the JPEG, effects OFF against all, plus the chart route's evidence
  (descriptor, outside-plane observation, active bytes equal to the chart);
- route: the bounded route's JPEGs against M44's fixed-address route for the same settings (JPEG-only mode, where both
  routes wrote at the same plane);
- films: the camera-side reference scene under each film, the selected film confirmed at the shot, region means in
  the scene's own layout (test_chart.film_scene) and differences against PROVIA.

Usage: python reports/m45_tools/analyze.py"""
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src')]
from x100t_dev import test_chart as T  # noqa: E402

RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m45-prov'


def jpeg(name, index=0):
    files = sorted((RUNS / name).glob('*.JPG'))
    return np.asarray(Image.open(files[index]).convert('RGB')) if len(files) > index else None


def state(name, shot=0):
    j = json.loads((RUNS / name / 'run.json').read_text())
    s = j['shots'][shot] if len(j.get('shots', [])) > shot else {}
    st = s.get('state') or {}
    return dict(failure=j.get('failure'), fsim=(s.get('modes') or {}).get('fsim'),
                **{k: st.get(k) for k in ('strength', 'halo', 'effect', 'blue', 'last_seed', 'clock', 'pitch', 'seed_mode', 'entered', 'grain_ok')},
                begin=[(b.get('plane'), b.get('width'), b.get('height'), b.get('encoded')) for b in st.get('log') or []],
                runtime=(j.get('runtime') or {}).get('code_buffer_commit', {}).get('sha256'))


def sha(a):
    return hashlib.sha256(a.tobytes()).hexdigest() if a is not None else None


def seeds():
    names = ['m45-seed0-clock0', 'm45-seed0-clock0-repeat', 'm45-seed0-clock1e8', 'm45-fixed-a', 'm45-fixed-b',
             'm45-seed0-two-shots', 'm45-seed0-M-16x9', 'm45-seed0-off', 'm45-chart-off']
    out = {n: dict(state=state(n), pixels=sha(jpeg(n))) for n in names if (RUNS / n / 'run.json').exists()}
    if 'm45-seed0-two-shots' in out:
        out['m45-seed0-two-shots']['second'] = dict(state=state('m45-seed0-two-shots', 1), pixels=sha(jpeg('m45-seed0-two-shots', 1)))
    p = {n: v['pixels'] for n, v in out.items()}
    checks = dict(
        same_clock_same_pixels=p.get('m45-seed0-clock0') == p.get('m45-seed0-clock0-repeat'),
        other_clock_differs=p.get('m45-seed0-clock0') != p.get('m45-seed0-clock1e8'),
        fixed_seed_ignores_clock=p.get('m45-fixed-a') == p.get('m45-fixed-b'),
        two_shots_differ=out.get('m45-seed0-two-shots', {}).get('pixels') != out.get('m45-seed0-two-shots', {}).get('second', {}).get('pixels'),
        off_unaffected_by_seed=p.get('m45-seed0-off') == p.get('m45-chart-off'))
    return dict(runs=out, checks=checks)


def raf_parts(path):
    data = path.read_bytes()
    out = {}
    for name, at in (('preview', 84), ('cfa_header', 92), ('cfa_data', 100)):
        offset, length = struct.unpack('>II', data[at:at + 8])
        out[name] = hashlib.sha256(data[offset:offset + length]).hexdigest()
    return out


def route_log(name):
    path = RUNS / name / 'chart-route.jsonl'
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def raw():
    rows = []
    for label in ('L-3x2', 'S-1x1'):
        off, on = f'm45-raw-{label}-off', f'm45-raw-{label}-all'
        if not all((RUNS / n / 'run.json').exists() for n in (off, on)):
            rows.append(dict(label=label, missing=True))
            continue
        a, b = (raf_parts(sorted((RUNS / n).glob('*.RAF'))[0]) for n in (off, on))
        ja, jb = jpeg(off), jpeg(on)
        rows.append(dict(label=label, off=off, on=on, same={k: a[k] == b[k] for k in a},
                         jpeg_same=sha(ja) == sha(jb), jpeg_size=list(ja.shape[1::-1]) if ja is not None else None,
                         states={n: state(n) for n in (off, on)}, route={n: route_log(n) for n in (off, on)}))
    return rows


def route():
    pairs = (('m45-route-halo-strong-warm', 'm44-halo-strong-warm'), ('m45-route-chrome-both-strong', 'm44-chrome-both-strong'),
             ('m45-route-all', 'm44-all'), ('m45-chart-off', 'm44-chart-off'))
    out = []
    for new, old in pairs:
        if not (RUNS / new / 'run.json').exists():
            out.append(dict(new=new, missing=True))
            continue
        a, b = jpeg(new), jpeg(old)
        out.append(dict(new=new, old=old, identical=sha(a) == sha(b),
                        mean_abs=round(float(np.abs(a.astype(int) - b.astype(int)).mean()), 4) if a is not None and b is not None and a.shape == b.shape else None,
                        route=route_log(new)))
    return out


def scene_regions(image):
    """Mean RGB in the scene's own regions, mapped onto the JPEG by relative position."""
    h, w = image.shape[:2]
    band = h / 5
    def mean(y0, y1, x0, x1):
        return [round(float(v), 2) for v in image[int(y0):int(y1), int(x0):int(x1)].reshape(-1, 3).mean(0)]
    grays = [mean(band * 0.2, band * 0.8, w * (k + 0.2) / 12, w * (k + 0.8) / 12) for k in range(12)]
    patches = {name: mean(band * 2.2, band * 2.8, w * (k + 0.2) / len(T.PATCHES), w * (k + 0.8) / len(T.PATCHES))
               for k, (name, _) in enumerate(T.PATCHES)}
    return dict(grays=grays, patches=patches)


def films():
    names = [('provia', 0), ('velvia', 3), ('astia', 1), ('eterna', 14), ('classic-neg', 15), ('acros', 20), ('card24', 24),
             ('eterna-cards', 14)]
    out, ref = {}, jpeg('m45-film-provia') if (RUNS / 'm45-film-provia' / 'run.json').exists() else None
    for name, value in names:
        run = f'm45-film-{name}'
        if not (RUNS / run / 'run.json').exists():
            out[name] = dict(missing=True)
            continue
        image = jpeg(run)
        row = dict(state=state(run), expected_fsim=value, pixels=sha(image), size=list(image.shape[1::-1]) if image is not None else None)
        if image is not None:
            row['regions'] = scene_regions(image)
            row['clipped'] = [round(float((image == v).any(-1).mean()), 4) for v in (0, 255)]
            if ref is not None and image.shape == ref.shape:
                row['mean_abs_vs_provia'] = round(float(np.abs(image.astype(int) - ref.astype(int)).mean()), 3)
        out[name] = row
    if 'card24' in out and 'eterna-cards' in out:
        out['card24_equals_eterna'] = out['card24'].get('pixels') == out['eterna-cards'].get('pixels')
    return out


def crops(results):
    PROV.joinpath('images').mkdir(parents=True, exist_ok=True)
    tiles = []
    for name in ('provia', 'velvia', 'astia', 'eterna', 'classic-neg', 'acros', 'card24'):
        image = jpeg(f'm45-film-{name}') if (RUNS / f'm45-film-{name}' / 'run.json').exists() else None
        if image is not None:
            tiles.append(np.asarray(Image.fromarray(image).resize((360, 240))))
    if tiles:
        Image.fromarray(np.concatenate(tiles, axis=1)).save(PROV / 'images' / 'films-camera-scene.png')


def main():
    results = dict(seeds=seeds(), raw=raw(), route=route(), films=films())
    (PROV / 'results.json').write_text(json.dumps(results, indent=1))
    crops(results)
    print(json.dumps(results['seeds']['checks']))
    for r in results['raw']:
        print('raw', r.get('label'), r.get('same'), r.get('jpeg_same'))
    for r in results['route']:
        print('route', r.get('new'), r.get('identical'), r.get('mean_abs'))
    for k, v in results['films'].items():
        if isinstance(v, dict):
            print('film', k, v.get('state', {}).get('fsim'), v.get('expected_fsim'), v.get('mean_abs_vs_provia'))


if __name__ == '__main__':
    main()
