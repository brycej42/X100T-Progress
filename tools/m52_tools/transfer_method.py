# SPDX-License-Identifier: GPL-2.0-or-later
"""M52: which X100VI -> X100T transfer reproduces X100T's own films? (X100T_M52_CALIBRATION.md)

Both bodies ship ASTIA, Velvia, PRO Neg. Std, PRO Neg. Hi and Classic Chrome (X100VI enums 1, 3, 11, 12, 13 = X100T film
values 1, 3, 11, 12, 13). For each, X100VI's version is carried onto X100T and compared with X100T's stock version
(its recorded register words, reports/rec-sweep-1, gain table included), in the film-stage integer model
(emulator/film_stage.develop) on synthetic camera-RGB patches: 24 gray levels and 108 colors (12 hues x 3
saturations x 3 levels). The transfer uses PROVIA only, so these five films are held out: none was used to fit it.

Variants: PROVIA unchanged (no transfer); direct (X100VI numbers as such: the M51 method for ETERNA, Bleach Bypass,
Nostalgic Neg., REALA ACE); relative curve only; relative curve and matrix; relative curve, matrix and chroma
(film_transfer.transfer, the M52 method). Luma bands are X100VI's in every transfer variant.
Output: CIE76 in nominal sRGB, model only. Usage: python reports/m52_tools/transfer_method.py [--json OUT]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import x100t_dev  # noqa: E402,F401
from emulator import film_stage as fs  # noqa: E402
from x100t_dev import film_transfer, x100vi_films  # noqa: E402
from m52_tools.measure import lab  # noqa: E402

SWEEP = DEV / 'reports/rec-sweep-1/rec-sweep.json'


def patches():
    levels = np.geomspace(8, 4000, 24)
    gray = np.stack([levels] * 3, 1)
    colors = []
    for level in (300, 900, 2000):
        for saturation in (0.25, 0.5, 0.8):
            for hue in range(0, 360, 30):
                a = np.radians(hue)
                colors.append(level * (1 + saturation * np.array([np.cos(a), np.cos(a - 2.094), np.cos(a + 2.094)])))
    return np.concatenate([gray, np.array(colors)])


def render(registers, rgb):
    y, cb, cr = fs.develop(registers, np.clip(np.round(rgb * 4), 0, 16383))
    y, cb, cr = y.astype(float), cb - 128.0, cr - 128.0
    out = np.stack([y + 1.402 * cr, y - 0.344136 * cb - 0.714136 * cr, y + 1.772 * cb], 1)
    return lab(np.clip(out, 0, 255))


def with_groups(base, matrix=None, segments=None, points=None, chroma=None, bands=None):
    words, d = dict(base), fs.decode(base)
    m = matrix or [v for row in d['matrix_q10'] for v in row]
    c = [chroma[0], chroma[1], chroma[3], chroma[2]] if chroma else d['chroma_q10']
    b = bands or (d['luma_band_bounds'], [(z['shift'], z['gain']) for z in d['luma_bands']])
    words.update(fs.encode([m[0:3], m[3:6], m[6:9]], segments or d['curve_widths'], points or d['curve_points'], c, b[0], b[1]))
    return words


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    stock = {r['fsim']: {int(k, 16): int(v, 16) for k, v in r['words'].items()} for r in json.loads(SWEEP.read_text())['rows']}
    engine, extracted, provia_t = film_transfer._context()
    generator = x100vi_films.generator()
    rgb = patches()
    out = dict(method=__doc__.split('\n\n')[1], films={})
    for name, value in film_transfer.SHARED.items():
        source = engine['films'][value]
        ids = source['tone'][0]['curve_ids_by_remap_slot'][0]
        direct_tone = generator.fit([engine['curves'][i] for i in ids])
        moved = film_transfer.transfer(value, engine, extracted, provia_t)
        band = source['luma_bands'][0]
        bands = (band['boundaries']['raw'], list(zip(band['values']['corrections'],
                                                     band['values']['gains_x256'] if band['enabled'] else [254] * 5)))
        vm = source['colour_matrix']['coefficients']['q10']
        vc = source['chroma_matrix']['coefficients']['q10_builder_order']
        base = stock[0]
        variants = {
            'PROVIA unchanged': base,
            'direct (M51 method)': with_groups(base, vm, direct_tone['segments'], direct_tone['points'], vc, bands),
            'relative curve': with_groups(base, vm, moved['segments'], moved['points'], vc, bands),
            'relative curve and matrix': with_groups(base, moved['matrix'], moved['segments'], moved['points'], vc, bands),
            'relative curve, matrix and chroma (M52)': with_groups(base, moved['matrix'], moved['segments'], moved['points'],
                                                                   moved['chroma'], bands)}
        target = render(stock[value], rgb)
        rows = {}
        for key, words in variants.items():
            got = render(words, rgb)
            d = np.linalg.norm(got - target, axis=1)
            rows[key] = dict(neutral_dL_mean=round(float(np.abs(got[:24, 0] - target[:24, 0]).mean()), 2),
                             dE76_mean=round(float(d.mean()), 2), dE76_p95=round(float(np.percentile(d, 95)), 2))
        out['films'][name] = rows
        print(name)
        for key, row in rows.items():
            print(f"  {key:42s} neutral |dL| {row['neutral_dL_mean']:5.2f}  dE76 mean {row['dE76_mean']:5.2f}  p95 {row['dE76_p95']:5.2f}")
    m52 = [out['films'][n]['relative curve, matrix and chroma (M52)']['dE76_mean'] for n in out['films']]
    m51 = [out['films'][n]['direct (M51 method)']['dE76_mean'] for n in out['films']]
    out['summary'] = dict(m52_mean=round(float(np.mean(m52)), 2), m51_mean=round(float(np.mean(m51)), 2),
                          m52_better_on_every_film=all(a < b for a, b in zip(m52, m51)))
    print(out['summary'])
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
