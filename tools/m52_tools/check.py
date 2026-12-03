# SPDX-License-Identifier: GPL-2.0-or-later
"""M52 evidence checks (X100T_M52_PHOTOGRAPHIC_COMPARISONS.md): stock output unchanged, the four changed films, the transfer
method (film-stage model and emulator), card films, recipes, favorites, effects, RAW+JPEG, sizes, restart, memory and
pass cost. Images compared on decoded pixels; RAFs on CFA data and the embedded preview. Emulator evidence only.
Usage: python reports/m52_tools/check.py [--json OUT]"""
import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.raw import raf_parts  # noqa: E402
from m52_tools.measure import delta, jpeg, measure  # noqa: E402
from m52_tools.runs import ADDED, STOCK  # noqa: E402

RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m52-prov'
CHANGED = ('eterna', 'bleach-bypass', 'nostalgic-neg', 'reala-ace')
MONO = ('monochrome', 'mono-ye', 'mono-r', 'mono-g', 'sepia', 'acros', 'acros-ye', 'acros-r', 'acros-g')
# IMAGE SIZE picker order (M43): L, M, S x 3:2, 16:9, 1:1.
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]


def report(run):
    path = RUNS / run / 'run.json'
    return json.loads(path.read_text()) if path.exists() else None


def pass_cost(run):
    passes = (report(run) or {}).get('passes') or []
    return passes[0]['end_instructions'] - passes[0]['start_instructions'] if passes else None


def scene_view(run):
    """The run's JPEG placed in scene coordinates: 3:2 fills 720 x 480; a 1:1 or 16:9 frame is a centered crop of the
    3:2 frame, so it covers only part of the scene. Returns (image, x0, y0, x1, y1) in scene pixels."""
    from PIL import Image
    from m52_tools.measure import H, W
    image = Image.open(jpeg(run)).convert('RGB')
    w, h = image.size
    if abs(w / h - 1.5) < 0.01:
        return np.asarray(image.resize((W, H), Image.BOX), float), 0, 0, W, H
    if w / h < 1.5:
        cw = round(H * w / h)
        return np.asarray(image.resize((cw, H), Image.BOX), float), (W - cw) // 2, 0, (W + cw) // 2, H
    ch = round(W * h / w)
    return np.asarray(image.resize((W, ch), Image.BOX), float), 0, (H - ch) // 2, W, (H + ch) // 2


def crop_delta(run, base):
    """Mean CIE76 over the 18 patches (inset as measure.regions) that lie wholly inside the run's frame, against base."""
    from m52_tools.measure import BAND, PATCH_NAMES, W, lab
    img, x0, y0, x1, y1 = scene_view(run)
    ref = scene_view(base)[0]
    pw, d = W // 18, []
    for k, _ in enumerate(PATCH_NAMES):
        a, b, top, bottom = k * pw + 8, (k + 1) * pw - 8, 2 * BAND + 16, 3 * BAND - 16
        if a >= x0 and b <= x1 and top >= y0 and bottom <= y1:
            mine = img[top - y0:bottom - y0, a - x0:b - x0].reshape(-1, 3).mean(0)
            theirs = ref[top:bottom, a:b].reshape(-1, 3).mean(0)
            d.append(float(np.linalg.norm(lab(mine) - lab(theirs))))
    return dict(patches=len(d), patch_dE_mean=round(float(np.mean(d)), 2) if d else None)


def preview(run):
    from PIL import Image
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    if not raws:
        return None
    parts = raf_parts(raws[-1])
    image = Image.open(io.BytesIO(parts['preview'])).convert('RGB')
    # The preview is the full 3:2 frame; a 1:1 or 16:9 JPEG is a crop, so its preview is compared with the L 3:2 shot.
    main_run = run if abs(Image.open(jpeg(run)).size[0] / Image.open(jpeg(run)).size[1] - 1.5) < 0.01 else 'm52-c-raw-l32'
    main = Image.open(jpeg(main_run)).convert('RGB').resize(image.size, Image.BOX)
    diff = np.abs(np.asarray(image, float) - np.asarray(main, float)).mean()
    return dict(size=list(image.size), mean_abs_vs_main=round(float(diff), 2),
                cfa_sha256=hashlib.sha256(parts['cfa_data']).hexdigest(), cfa_bytes=len(parts['cfa_data']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    m = {}
    for slug, _ in STOCK + ADDED:
        m[slug] = (measure('m52-b-' + slug), measure('m52-a-' + slug))
        check(f'{slug}: before and after ran', all(m[slug]))
    films = {slug: delta(a, b) for slug, (b, a) in m.items() if a and b}
    out['films'] = {slug: dict(films[slug], before={k: m[slug][0][k] for k in ('neutral_L', 'black', 'black_clip', 'saturation',
                                                                                'separation', 'neutral_chroma_max')},
                               after={k: m[slug][1][k] for k in ('neutral_L', 'black', 'black_clip', 'saturation', 'separation',
                                                                 'neutral_chroma_max', 'shadow_contrast', 'midtone_contrast',
                                                                 'highlight_compression', 'white', 'white_clip', 'ramp_monotonic')})
                    for slug in films}
    check('stock films: all 11 pixel-identical before and after', all(films[s]['identical'] for s, _ in STOCK))
    check('unchanged added films (Classic Neg., ACROS x4) pixel-identical',
          all(films[s]['identical'] for s, _ in ADDED if s not in CHANGED))
    check('the four changed films differ from M51', all(not films[s]['identical'] for s in CHANGED))
    check('changed films: step 1 no lighter than M51 (the X100VI toe removed)',
          all(m[s][1]['neutral_L'][1] <= m[s][0]['neutral_L'][1] for s in CHANGED))
    check('changed films: dark ground within 2 L* of stock PROVIA', all(m[s][1]['black'] <= m['provia'][1]['black'] + 2 for s in CHANGED))
    check('every film: tone ramp monotonic', all(m[s][1]['ramp_monotonic'] for s in m))
    check('monochrome films: neutral (gray-step chroma <= 0.05)', all(m[s][1]['neutral_chroma_max'] <= 0.05 for s in MONO))
    check('REALA ACE tone equals PROVIA on the gray steps (same source curve)',
          max(abs(a - b) for a, b in zip(m['reala-ace'][1]['neutral_L'], m['provia'][1]['neutral_L'])) < 1.5)

    method = json.loads((PROV / 'transfer-method.json').read_text())
    out['transfer_model'] = method['summary']
    check('transfer method (model): relative beats direct on all five held-out films', method['summary']['m52_better_on_every_film'])
    out['transfer_emulator'] = {}
    for stock, direct, relative in (('velvia', 'm52-t-205', 'm52-t-206'), ('classic-chrome', 'm52-t-207', 'm52-t-208')):
        target = measure('m52-a-' + stock)
        d, r = delta(measure(direct), target), delta(measure(relative), target)
        p = delta(measure('m52-a-provia'), target)
        out['transfer_emulator'][stock] = dict(provia=p, direct=d, relative=r)
        check(f'transfer method (emulator): X100VI {stock} relative closer to X100T stock than direct',
              r['patch_dE_mean'] < d['patch_dE_mean'] and r['patch_dE_mean'] < p['patch_dE_mean'])
    picker = (report('m52-t-205') or {}).get('pickers', {})
    check('card films 209 (malformed) and 210 (unknown base) refused in every picker',
          picker and all(set(v) >= {29, 30, 31, 32} and not ({33, 34} & set(v)) for v in picker.values()))

    pairs = {'card film 203 (base eterna) = ETERNA': ('m52-c-card203', 'm52-a-eterna'),
             'card film 204 (base classic-neg) = Classic Neg.': ('m52-c-card204', 'm52-a-classic-neg'),
             'recipe-applied ETERNA + every effect = chosen by hand': ('m52-c-recipe-every', 'm52-c-manual-every'),
             'favorite C1 recall = recipe applied': ('m52-c-fav-every', 'm52-c-recipe-every'),
             'cold restart keeps ETERNA (media saved with no shot, halted; shot without choosing)': ('m52-p-eterna-b', 'm52-a-eterna'),
             'cold restart keeps stock Velvia (control, same path)': ('m52-p-velvia-b', 'm52-a-velvia'),
             'RAW+JPEG L 3:2: JPEG = JPEG-only': ('m52-c-raw-l32', 'm52-a-eterna'),
             'RAW+JPEG S 1:1: JPEG = JPEG-only S 1:1': ('m52-c-raw-s11', 'm52-c-size8')}
    out['pairs'] = {}
    for name, (a, b) in pairs.items():
        ma, mb = measure(a), measure(b)
        out['pairs'][name] = delta(ma, mb) if ma and mb else None
        check(name, ma and mb and ma['pixels_sha256'] == mb['pixels_sha256'])
    # The other save path (a shot first, media saved at the end without --halt) came back as ASTIA for ETERNA; the same
    # path with stock Velvia is its control. Recorded, and checked only for ETERNA and Velvia behaving alike.
    keep = {}
    for name, film in (('m52-c-keep-b', 'eterna'), ('m52-c-keepv-b', 'velvia')):
        got = measure(name)
        if got:
            nearest = min(((delta(got, measure('m52-a-' + slug))['patch_dE_mean'], slug) for slug, _ in STOCK + ADDED))
            keep[name] = dict(saved=film, renders_as=nearest[1], dE=nearest[0])
    out['shot_then_save_path'] = keep
    check('shot-then-save restart path: ETERNA and the stock Velvia control behave alike',
          len(keep) == 2 and (keep['m52-c-keep-b']['renders_as'] == 'eterna') == (keep['m52-c-keepv-b']['renders_as'] == 'velvia'))
    every, off = measure('m52-c-manual-every'), measure('m52-a-eterna')
    check('effects active on ETERNA (every effect differs from off)', every and off and every['pixels_sha256'] != off['pixels_sha256'])
    acros = measure('m52-c-acros-every')
    out['acros_every'] = dict(neutral_chroma_max=acros['neutral_chroma_max'], saturation=acros['saturation']) if acros else None
    check('ACROS + every effect (halation NEUTRAL) stays neutral', acros and acros['neutral_chroma_max'] <= 0.05 and acros['saturation'] <= 0.05)

    raws = {r: preview(r) for r in ('m52-c-raw-l32', 'm52-c-raw-s11')}
    out['raw'] = raws
    check('RAF written for L 3:2 and S 1:1, CFA samples identical (sensor data independent of film and size)',
          all(raws.values()) and raws['m52-c-raw-l32']['cfa_sha256'] == raws['m52-c-raw-s11']['cfa_sha256'])
    check('embedded RAF preview shows the developed ETERNA image (mean |diff| to main JPEG < 6)',
          all(v and v['mean_abs_vs_main'] < 6 for v in raws.values()))
    out['sizes'] = {}
    base = measure('m52-a-eterna')
    for k in range(9):
        run = 'm52-a-eterna' if k == 0 else f'm52-c-size{k}'
        got = measure(run)
        cropped = crop_delta(run, 'm52-a-eterna') if got else None
        out['sizes'][run] = dict(size=got and got['size'], vs_l32=cropped)
        check(f'size {k}: {SIZES[k][0]}x{SIZES[k][1]}, ETERNA rendered (visible patches dE to L 3:2 < 3)',
              got and tuple(got['size']) == SIZES[k] and cropped['patches'] >= 10 and cropped['patch_dE_mean'] < 3)
    shots = [jpeg(f'm52-u-picker')] if (RUNS / 'm52-u-picker').exists() else []
    panels = sorted((RUNS / 'm52-u-picker').glob('drive-*.png')) if shots is not None else []
    out['ui_frames'] = [p.name for p in panels]
    check('native picker screenshots recorded', len(panels) >= 6 and not (report('m52-u-picker') or {}).get('failure'))

    layout = (report('m52-a-eterna') or {}).get('memory_layout') or {}
    image = (report('m52-a-eterna') or {}).get('code_bytes')
    adapter = json.loads((DEV / 'reports/film-processing/build/manifest.json').read_text())['size']
    out['memory'] = dict(mod_image=image, adapter=adapter, m51_mod_image=299428, m51_adapter=5420,
                         layout={k: v for k, v in layout.items() if k != 'spill experiment'} if isinstance(layout, dict) else layout)
    check('memory: mod image 299,428 and adapter 5,420 bytes (unchanged; four recipe rows changed in place)',
          image == 299428 and adapter == 5420)
    cost = {s: (pass_cost('m52-b-' + s), pass_cost('m52-a-' + s)) for s in CHANGED}
    out['pass_instructions'] = cost
    check('still pass cost of the changed films within 0.5 % of M51', all(b and abs(a - b) <= 0.005 * b for b, a in cost.values()))
    failures = [r for r in [f'm52-a-{s}' for s, _ in STOCK + ADDED] + [f'm52-b-{s}' for s, _ in STOCK + ADDED]
                if (report(r) or {}).get('failure')]
    check('no run failed', not failures)

    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
