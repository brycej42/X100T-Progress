# SPDX-License-Identifier: GPL-2.0-or-later
"""M56 evidence checks (X100T_M56_FILM_BORDERS.md, X100T_M56_CREATIVE_MENU.md, X100T_M56_IMAGE_QUALITY.md): native FILM BORDERS
through SHOOTING MENU 6 > CREATIVE EFFECTS > FILM BORDERS, measured on the saved JPEGs; recipes, SAVE, RESET (OK, CANCEL,
BACK), C2-C7, restart, RAW+JPEG, card film and the menu tabs. Emulator evidence only.
Usage: python reports/m56_tools/check.py [--json OUT]"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.raw import raf_parts  # noqa: E402
from m50_tools.check import card_files  # noqa: E402

RUNS = DEV / 'reports/custom-run'
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]
STYLES = ('negative', 'slide', 'instant', 'thin', 'conversion')


def report(run):
    path = RUNS / run / 'run.json'
    return json.loads(path.read_text()) if path.exists() else None


def image(run):
    files = sorted((RUNS / run).glob('DSCF*.JPG'))
    return np.asarray(Image.open(files[-1]).convert('YCbCr')).astype(int) if files else None


def digest(run):
    im = image(run)
    return hashlib.sha256(im.astype(np.uint8).tobytes()).hexdigest() if im is not None else None


def values(run):
    return list(struct.unpack('<13I', bytes.fromhex(report(run)['peek']['0x5f0500'])[:52]))


def border_report(run):
    words = struct.unpack('<64I', bytes.fromhex(report(run)['peek']['0x5f2a00']))
    return dict(drawn=words[58], frame=words[59], framed=words[60], window=(words[61] & 0xffff, words[61] >> 16))


def cfa(run):
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    return hashlib.sha256(raf_parts(raws[-1])['cfa_data']).hexdigest() if raws else None


def thickness(frame, base):
    """Rows (top, bottom) and columns (left, right) that differ from the unframed shot, along a column near the right and the middle row."""
    d = np.abs(frame - base).max(2) > 12
    h, w = d.shape
    # The top is measured at x 600 (a dark grey step), the bottom at x 4700 (mid-grey ground): elsewhere the chart is
    # itself white or black there, which a white or black frame cannot differ from.
    row = h // 2
    run = lambda line: int(np.argmin(line)) if not line.all() else len(line)
    # Largest run over four columns: one may meet a perforation or chart content the frame's own colour hides.
    cols = (600, 1700, 3100, w - 196)
    return dict(top=max(run(d[:, c]) for c in cols), bottom=max(run(d[::-1, c]) for c in cols), left=run(d[row, :]), right=run(d[row, ::-1]), size=[w, h])


def passes(run):
    p = (report(run) or {}).get('passes') or []
    return p[0]['end_instructions'] - p[0]['start_instructions'] if p else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    import x100t_dev  # noqa: F401  (card files)
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    runs = [p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith('m56-')]
    out['failed'] = sorted(r for r in runs if (report(r) or {'failure': 'no report'}).get('failure'))
    check('no M56 run failed', not out['failed'])
    off = image('m56-n-off')
    check('BORDERS OFF = M55 effects-off chart (pixel-identical)', digest('m56-n-off') == digest('m55-n-off'))
    check('BORDERS OFF ignores STYLE (two styles chosen, borders off: identical to OFF)',
          digest('m56-n-off-style1') == digest('m56-n-off-style4') == digest('m56-n-off'))
    out['styles'] = {}
    for i, name in enumerate(STYLES):
        run = f'm56-n-{name}'
        out['styles'][name] = dict(values=values(run)[11:], report=border_report(run), thickness=thickness(image(run), off))
        check(f'{name}: page values reach the pass and the frame is drawn (style {i})',
              values(run)[11:] == [1, i] and border_report(run)['drawn'] == 1 + i)
    t = {n: out['styles'][n]['thickness'] for n in STYLES}
    h = 3264
    check('35MM NEGATIVE and SLIDE: bands 8.5 % of the height (+-2 px after JPEG), sides a fifth of a band',
          all(abs(t[n]['top'] - h * 85 // 1000) <= 2 and abs(t[n]['bottom'] - h * 85 // 1000) <= 2
              and abs(t[n]['left'] - h * 85 // 1000 // 5) <= 2 and abs(t[n]['right'] - h * 85 // 1000 // 5) <= 2 for n in ('negative', 'slide')))
    ti = h * 4 // 100
    check('INSTANT: 4 % of the shorter side at the top and sides, 3.5 times at the bottom (+-2 px)',
          abs(t['instant']['top'] - ti) <= 2 and abs(t['instant']['bottom'] - ti * 7 // 2) <= 2 and abs(t['instant']['left'] - ti) <= 2)
    check('THIN BLACK: 1.2 % of the shorter side (+-2 px)', all(abs(t['thin'][k] - h * 12 // 1000) <= 2 for k in ('top', 'bottom', 'left', 'right')))
    check('35-TO-120: the sides are untouched', t['conversion']['left'] == 0 and t['conversion']['right'] == 0)
    # ---- sizes and aspect ratios, in final JPEG pixels ----
    out['sizes'] = {}
    for k in range(1, 9):
        run = f'm56-n-negative-size{k}'
        im = image(run)
        rep = border_report(run)
        out['sizes'][k] = dict(size=[im.shape[1], im.shape[0]], window=rep['window'])
        check(f'size {k}: {SIZES[k][0]}x{SIZES[k][1]} framed in its saved window', (im.shape[1], im.shape[0]) == SIZES[k] and rep['drawn'] == 1)
    for suffix, size in (('l169', SIZES[1]), ('s11', SIZES[8])):
        for i, name in enumerate(STYLES):
            run = f'm56-n-{name}-{suffix}'
            im = image(run)
            out['sizes'][f'{name}-{suffix}'] = dict(size=[im.shape[1], im.shape[0]], window=border_report(run)['window'])
        check(f'every style at {suffix}: JPEG {size[0]}x{size[1]}, frame drawn', all(
            tuple(image(f'm56-n-{n}-{suffix}').shape[1::-1]) == size and border_report(f'm56-n-{n}-{suffix}')['drawn'] for n in STYLES))
    # ---- RAW ----
    check('RAW+JPEG L 3:2: CFA identical with a frame and without', cfa('m56-n-raw-l32') and cfa('m56-n-raw-l32') == cfa('m56-n-raw-l32-off'))
    check('RAW+JPEG S 1:1 35-TO-120: CFA unchanged; JPEG 1664x1664', cfa('m56-n-raw-s11') == cfa('m56-n-raw-l32-off')
          and tuple(image('m56-n-raw-s11').shape[1::-1]) == (1664, 1664))
    # ---- films ----
    check('scene: PROVIA, ETERNA, ACROS, card film 200 with every effect, and every effect + leaks + border ran framed',
          all(border_report(r)['drawn'] for r in ('m56-n-scene-provia', 'm56-n-scene-eterna', 'm56-n-scene-acros', 'm56-n-scene-card200', 'm56-n-scene-every')))
    # ---- recipes, save ----
    check('recipe (Velvia, film_borders on, slide) = the same chosen by hand', digest('m56-n-recipe') == digest('m56-n-manual-velvia')
          and values('m56-n-recipe')[11:] == [1, 1])
    lib = struct.unpack('<16I', bytes.fromhex(report('m56-n-recipe')['peek']['0x5f2600']))
    check('a recipe with an invalid film_borders_style is refused whole (one of two listed)', lib[12] == 1)
    saved = [v for k, v in (card_files('m56-n-save') or {}).items() if '/RECIPES/REC' in k]
    text = saved[0].decode() if saved and isinstance(saved[0], (bytes, bytearray)) else (saved[0] if saved else '')
    out['saved_recipe'] = text
    check('SAVE CURRENT SETTINGS writes film_borders on, film_borders_style thin', '"film_borders": "on"' in text and '"film_borders_style": "thin"' in text)
    # ---- reset ----
    check('FILM EFFECTS RESET OK: every value back to its default (borders OFF); shot = effects-off',
          values('m56-n-reset-ok') == [0] * 13 and digest('m56-n-reset-ok') == digest('m56-n-off'))
    for choice in ('cancel', 'back'):
        check(f'FILM EFFECTS RESET {choice.upper()}: nothing changes (every effect and INSTANT kept)',
              values(f'm56-n-reset-{choice}') == [2, 1, 4, 2, 2, 2, 2, 7, 2, 2, 1, 1, 2])
    # ---- C2-C7 ----
    for slot in range(2, 8):
        check(f'C{slot}: saved with a border, recalled after OFF = chosen by hand',
              values(f'm56-n-c{slot}')[11] == 1 and digest(f'm56-n-c{slot}') == digest(f'm56-n-manual-c{slot}'))
    # ---- restart ----
    check('restart: media saved after stock power-off keep BORDERS ON, 35-TO-120; cold boot shot framed the same way',
          report('m56-n-keep').get('save_point') == 'after stock power-off' and values('m56-n-keep-b')[11:] == [1, 4]
          and border_report('m56-n-keep-b')['drawn'] == 5)
    # ---- menu ----
    tabs = report('m56-n-tabs').get('cursors') or []
    out['tab_cursors'] = tabs
    check('tabs: SHOOTING 0-5, SET-UP 9-11, PLAYBACK 6-8 (playback mode) all reached', {0, 1, 2, 3, 4, 5, 9, 10, 11, 6, 7, 8} <= set(tabs))
    import glob
    from PIL import Image as _I
    f = sorted(glob.glob(str(RUNS / 'm56-u-style0-check' / 'drive-*-panel.png')))[-1]
    a = np.asarray(_I.open(f).convert('L')).astype(int)[246:288, 300:720] > 120
    edge = 300 + int(np.nonzero(a.any(0))[0].max())
    out['negative_value_edge'] = edge
    check('35MM NEGATIVE value right-aligned at stock\'s value edge (651 +-1)', abs(edge - 651) <= 1)
    # ---- memory, cost ----
    image_bytes = report('m56-n-off')['code_bytes']
    out['memory'] = dict(mod_image=image_bytes, m55=313604, cost=image_bytes - 313604, headroom=0x50000 - image_bytes)
    check('memory: image within its region', 0x50000 - image_bytes > 0)
    out['cost'] = {r: passes(r) for r in ['m56-n-off'] + [f'm56-n-{n}' for n in STYLES] + ['m56-n-scene-every-noborder', 'm56-n-scene-every']}
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
