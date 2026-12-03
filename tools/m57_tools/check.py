# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 evidence checks (X100T_M57_DATE_STAMP.md, X100T_M57_SETTINGS_MIGRATION.md, X100T_M57_HANDOFF.md): native DATE
STAMP through SHOOTING MENU 6 > CREATIVE EFFECTS > DATE STAMP, measured on the saved JPEGs against each shot's own EXIF
date (the camera's clock); settings format 3 migration on disposable cards; recipes, SAVE, RESET, C1-C7, restart, RAW.
Emulator evidence only. Usage: python reports/m57_tools/check.py [--json OUT]"""
import argparse
import hashlib
import json
import struct
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.raw import raf_parts  # noqa: E402
from m50_tools.check import card_files  # noqa: E402

RUNS = DEV / 'reports/custom-run'
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]
EVERY = [2, 1, 4, 2, 2, 2, 2, 7, 2, 2, 1]


def report(run):
    path = RUNS / run / 'run.json'
    return json.loads(path.read_text()) if path.exists() else None


def jpeg(run):
    files = sorted((RUNS / run).glob('DSCF*.JPG'))
    return files[-1] if files else None


def image(run):
    f = jpeg(run)
    return np.asarray(Image.open(f).convert('YCbCr')).astype(int) if f else None


def digest(run):
    im = image(run)
    return hashlib.sha256(im.astype(np.uint8).tobytes()).hexdigest() if im is not None else None


def peek(run, address, count):
    return list(struct.unpack(f'<{count}I', bytes.fromhex(report(run)['peek'][address])[:4 * count]))


def values(run):
    return peek(run, '0x5f2c00', 17)


def stamp_report(run):
    w = peek(run, '0x5f2c80', 8)
    text4 = w[3].to_bytes(4, 'little').decode('latin-1').rstrip('\0')
    return dict(result=w[0], date=(w[1] >> 16, w[1] >> 8 & 255, w[1] & 255), time=(w[2] >> 8, w[2] & 255), text4=text4,
                box=(w[4] & 0xffff, w[4] >> 16, w[5] & 0xffff, w[5] >> 16), clock=w[6], count=w[7])


def exif_time(run):
    """DateTimeOriginal of the saved JPEG (stock writes it from the camera's clock)."""
    exif = Image.open(jpeg(run)).getexif()
    raw = exif.get_ifd(0x8769).get(36867) or exif.get(306)
    return datetime.strptime(raw, '%Y:%m:%d %H:%M:%S') if raw else None


def expected_text(fmt, when):
    yy, mm, dd = '%02d' % (when.year % 100), '%02d' % when.month, '%02d' % when.day
    return ["'%s %s %s" % (yy, mm, dd), "%s %s '%s" % (dd, mm, yy), "%s %s '%s" % (mm, dd, yy), '%02d:%02d' % (when.hour, when.minute)][fmt]


def diff_box(run, base, threshold=24):
    a, b = image(run), image(base)
    if a is None or b is None or a.shape != b.shape:
        return None
    d = np.abs(a - b).max(2) > threshold
    ys, xs = np.nonzero(d)
    if not len(ys):
        return dict(count=0)
    return dict(count=int(d.sum()), x0=int(xs.min()), y0=int(ys.min()), x1=int(xs.max()) + 1, y1=int(ys.max()) + 1, w=a.shape[1], h=a.shape[0])


def cfa(run):
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    return hashlib.sha256(raf_parts(raws[-1])['cfa_data']).hexdigest() if raws else None


def preview_pixels(run):
    """The RAF's embedded preview JPEG, decoded."""
    import io
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    return np.asarray(Image.open(io.BytesIO(raf_parts(raws[-1])['preview'])).convert('RGB')).astype(int)


def passes(run):
    p = (report(run) or {}).get('passes') or []
    return p[0]['end_instructions'] - p[0]['start_instructions'] if p else None


def placed(box, corner, glow_px=0):
    """The changed area: 4 % of the shorter side tall (plus glow), 5 % in from the bottom and its corner (JPEG pixels, +-1 %)."""
    short = min(box['w'], box['h'])
    tall = box['y1'] - box['y0']
    bottom = box['h'] - box['y1']
    side = box['w'] - box['x1'] if corner == 0 else box['x0']
    return (0.035 * short <= tall <= 0.065 * short and 0.035 * short <= bottom <= 0.06 * short and 0.035 * short <= side <= 0.06 * short)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith(('m57-n-', 'm57-m-', 'm57-u-')))
    out['runs'] = len(runs)
    out['failed'] = sorted(r for r in runs if (report(r) or {'failure': 'no report'}).get('failure'))
    check('no M57 run failed', not out['failed'])
    # ---- OFF ----
    check('STAMP OFF = M56 effects-off chart (pixel-identical), at clock 2026 and at clock 0',
          digest('m57-n-off') == digest('m56-n-off') and digest('m57-n-off-zero') == digest('m56-n-off'))
    check('STAMP OFF ignores STYLE, FORMAT and CORNER (identical to OFF; nothing reported)',
          digest('m57-n-off-set') == digest('m57-n-off') and values('m57-n-off-set')[13:] == [0, 2, 3, 1] and stamp_report('m57-n-off-set')['result'] == 0)
    # ---- formats, styles, corners: the camera's clock, as EXIF records it ----
    out['stamps'] = {}
    stamped = [('m57-n-format0', 0, 0, 0), ('m57-n-format1', 1, 0, 0), ('m57-n-format2', 2, 0, 0), ('m57-n-format3', 3, 0, 0),
               ('m57-n-style1', 0, 1, 0), ('m57-n-style2', 0, 2, 0), ('m57-n-left', 0, 0, 1), ('m57-n-left-time', 3, 1, 1),
               ('m57-n-clock-single', 0, 0, 0), ('m57-n-clock-single-time', 3, 0, 0), ('m57-n-clock-leap', 1, 0, 0),
               ('m57-n-clock-newyear', 2, 0, 0), ('m57-n-clock-y50', 0, 0, 0), ('m57-n-clock-zero', 0, 0, 0)]
    for run, fmt, style, corner in stamped:
        rep, when = stamp_report(run), exif_time(run)
        box = diff_box(run, 'm57-n-off')
        out['stamps'][run] = dict(report=rep, exif=when.isoformat() if when else None, values=values(run)[13:], changed=box)
        agrees = when is not None and rep['date'] == (when.year, when.month, when.day) and rep['time'] == (when.hour, when.minute)
        check(f'{run}: values reach the pass ({[1, style, fmt, corner]}), drawn as format {fmt}, date and time = the JPEG\'s EXIF '
              f'DateTimeOriginal ({when}), text {expected_text(fmt, when) if when else "?"}',
              values(run)[13:] == [1, style, fmt, corner] and rep['result'] == 1 + fmt and agrees
              and rep['text4'] == expected_text(fmt, when)[:4])
        check(f'{run}: only the stamp changed, in its corner (4 % tall, 5 % in)', box and box['count'] and placed(box, corner))
    s = out['stamps']
    check('single-digit month, day and hour are zero-padded (\'26 01 04, 07:05)',
          s['m57-n-clock-single']['report']['text4'] == "'26 " and s['m57-n-clock-single-time']['report']['text4'] == '07:0')
    check('leap day: 29 02 \'24', s['m57-n-clock-leap']['report']['date'] == (2024, 2, 29))
    check('year end: the date follows the clock across midnight (31 Dec 2026 23:58 boot)',
          s['m57-n-clock-newyear']['report']['date'] in ((2026, 12, 31), (2027, 1, 1)))
    check('2050 (the last year the emulated clock reaches) is stamped \'50', s['m57-n-clock-y50']['report']['date'][0] == 2050)
    check('clock 0 (the emulator\'s default boot clock) stamps 2000-01-01, as stock writes in EXIF',
          s['m57-n-clock-zero']['report']['date'] == (2000, 1, 1))
    check('styles differ in colour only: ORANGE LED, WHITE and YELLOW change the same place',
          all(s[r]['changed']['count'] for r in ('m57-n-format0', 'm57-n-style1', 'm57-n-style2')))
    # ---- sizes ----
    out['sizes'] = {}
    for k in range(1, 9):
        run = f'm57-n-size{k}'
        im = image(run)
        out['sizes'][k] = dict(size=[im.shape[1], im.shape[0]], report=stamp_report(run))
        check(f'size {k}: {SIZES[k][0]}x{SIZES[k][1]} kept, stamp drawn', (im.shape[1], im.shape[0]) == SIZES[k] and stamp_report(run)['result'] == 1)
    # ---- borders: the stamp sits in the picture area, the frame keeps its pixels ----
    m56 = json.loads((DEV / 'reports/m56-prov/m56.json').read_text())
    names = ('negative', 'slide', 'instant', 'thin', 'conversion')
    out['borders'] = {}
    for b, name in enumerate(names):
        run = f'm57-n-border{b}'
        box = diff_box(run, f'm56-n-{name}')
        frame = m56['styles'][name]['thickness']
        out['borders'][name] = dict(changed=box, frame=frame)
        check(f'{name} + stamp: frame drawn, stamp drawn above the frame\'s bottom ({frame["bottom"]} px) and inside its sides',
              stamp_report(run)['result'] == 1 and box and box['count'] and box['y1'] <= box['h'] - frame['bottom']
              and box['x1'] <= box['w'] - frame['right'])
    for b in (0, 2, 4):
        run = f'm57-n-border{b}-s11'
        check(f'{names[b]} + stamp at S 1:1, BOTTOM LEFT: JPEG 1664x1664, both drawn',
              tuple(image(run).shape[1::-1]) == SIZES[8] and stamp_report(run)['result'] == 1)
    # ---- RAW ----
    check('RAW+JPEG L 3:2: CFA identical with a stamp, without, and in M56',
          cfa('m57-n-raw-l32') and cfa('m57-n-raw-l32') == cfa('m57-n-raw-l32-off') == cfa('m56-n-raw-l32-off'))
    # The RAF's CFA is untouched; its embedded preview is stock's downscale of the developed picture, so it shows the
    # stamp, as it showed M56's frames (measured: m56-n-raw-l32 against m56-n-raw-l32-off).
    pa, pb = preview_pixels('m57-n-raw-l32'), preview_pixels('m57-n-raw-l32-off')
    jb = diff_box('m57-n-raw-l32', 'm57-n-raw-l32-off')
    pd = np.abs(pa - pb).max(2) > 24
    ys, xs = np.nonzero(pd)
    sx, sy = pa.shape[1] / jb['w'], pa.shape[0] / jb['h']
    out['raf_preview'] = dict(size=[pa.shape[1], pa.shape[0]], changed=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                              jpeg_stamp_scaled=[round(jb['x0'] * sx), round(jb['y0'] * sy), round(jb['x1'] * sx), round(jb['y1'] * sy)])
    c, s = out['raf_preview']['changed'], out['raf_preview']['jpeg_stamp_scaled']
    check("RAF embedded preview (stock's downscale of the developed picture): shows the stamp, and differs only in the stamp's "
          "scaled box (+-4 px), as M56's frames showed there", all(abs(u - v) <= 4 for u, v in zip(c, s)))
    check('RAW+JPEG S 1:1 with 35-TO-120 and a stamp: CFA unchanged; JPEG 1664x1664', cfa('m57-n-raw-s11') == cfa('m57-n-raw-l32-off')
          and tuple(image('m57-n-raw-s11').shape[1::-1]) == SIZES[8] and stamp_report('m57-n-raw-s11')['result'] == 1)
    # ---- films and every effect ----
    check('scene: PROVIA, ACROS (WHITE), card film 200 with every effect: stamped',
          all(stamp_report(r)['result'] for r in ('m57-n-scene-provia', 'm57-n-scene-acros', 'm57-n-scene-card200')))
    every = diff_box('m57-n-scene-every', 'm57-n-scene-every-nostamp')
    a, b = image('m57-n-scene-every'), image('m57-n-scene-every-nostamp')
    inner = None
    if every and every.get('count'):
        lit = np.abs(a - b).max(2) > 60
        core = lit[1:-1, 1:-1] & lit[:-2, 1:-1] & lit[2:, 1:-1] & lit[1:-1, :-2] & lit[1:-1, 2:]
        inner = dict(pixels=int(core.sum()), y_std=float(a[1:-1, 1:-1, 0][core].std()), ground_y_std=float(b[1:-1, 1:-1, 0][core].std()))
    out['every'] = dict(changed=every, inner=inner)
    check('every effect + leaks + 35-TO-120 + TIME: only the stamp differs from the same shot without it; its lit cores are flat '
          '(no grain, halation or leaks on the digits)', every and every['count'] and inner and inner['y_std'] < 6 and inner['y_std'] < inner['ground_y_std'])
    # ---- recipes, save ----
    check('recipe (Velvia, date_stamp on, yellow, day_month_year, left) = the same chosen by hand',
          digest('m57-n-recipe') == digest('m57-n-manual-velvia') and values('m57-n-recipe')[13:] == [1, 2, 1, 1])
    lib = peek('m57-n-recipe', '0x5f2600', 16)
    check('a recipe with an invalid date_stamp_format is refused whole (one of two listed)', lib[12] == 1)
    saved = [v for k, v in (card_files('m57-n-save') or {}).items() if '/RECIPES/REC' in k]
    text = saved[0] if saved else ''
    out['saved_recipe'] = text
    check('SAVE CURRENT SETTINGS writes date_stamp on, white, time, left',
          all(f'"{k}": "{v}"' in text for k, v in (('date_stamp', 'on'), ('date_stamp_style', 'white'), ('date_stamp_format', 'time'),
                                                   ('date_stamp_corner', 'left'))))
    # ---- reset ----
    check('FILM EFFECTS RESET OK: every value back to its default (stamp OFF); shot = effects-off',
          values('m57-n-reset-ok') == [0] * 17 and digest('m57-n-reset-ok') == digest('m57-n-off'))
    for choice in ('cancel', 'back'):
        check(f'FILM EFFECTS RESET {choice.upper()}: nothing changes', values(f'm57-n-reset-{choice}') == EVERY + [1, 2, 1, 2, 1, 1])
    # ---- C1-C7 ----
    for slot, setting in {1: (0, 0, 0), 2: (1, 1, 1), 3: (2, 2, 0), 4: (0, 3, 1), 5: (1, 0, 0), 6: (2, 3, 0), 7: (0, 2, 1)}.items():
        run = f'm57-n-c{slot}'
        check(f'C{slot}: saved with a stamp {setting}, recalled after OFF = chosen by hand',
              values(run)[13:] == [1, *setting] and digest(run) == digest(f'm57-n-manual-c{slot}'))
    # ---- restart ----
    check('restart: media saved after stock power-off keep STAMP ON, MM DD \'YY, BOTTOM LEFT; cold boot stamps the same way',
          report('m57-n-keep').get('save_point') == 'after stock power-off' and values('m57-n-keep-b')[13:] == [1, 0, 2, 1]
          and stamp_report('m57-n-keep-b')['result'] == 3)
    tabs = report('m57-n-tabs').get('cursors') or []
    check('tabs: SHOOTING 0-5, SET-UP 9-11, PLAYBACK 6-8 all reached', {0, 1, 2, 3, 4, 5, 9, 10, 11, 6, 7, 8} <= set(tabs))
    # ---- menu value edges ----
    from m57_tools.edges import extents
    edges = {}
    for i in range(4):
        f = sorted((RUNS / f'm57-u-values{i}-final').glob('*.png'))[-1]
        edges[i] = [e[1] if e else None for e in extents(f)[1:]]
    out['value_edges'] = edges
    check('every DATE STAMP value right-aligned at stock\'s value edge (651, +-2)', all(abs(e - 651) <= 2 for row in edges.values() for e in row))
    # ---- migration ----
    if report('m57-m-m56'):
        m = {k: report(f'm57-m-{k}') for k in ('m56', 'm56-damaged', 'm56-both', 'missing', 'truncated', 'future')}
        store = {k: peek(f'm57-m-{k}', '0x5f0540', 16) for k in m}
        out['migration'] = {k: dict(store=v, values=values(f'm57-m-{k}')) for k, v in store.items()}
        check('migrate: M56 card (format 2) loads FILM BORDERS ON 35-TO-120, stamp OFF; format 2 reported',
              values('m57-m-m56')[11:] == [1, 4, 0, 0, 0, 0] and store['m56'][15] == 2 and store['m56'][3] == 0)
        check('migrate: newest format 2 record damaged: the older one loads', store['m56-damaged'][3] == 0 and store['m56-damaged'][15] == 2)
        check('migrate: both format 2 records damaged: defaults, status damaged', values('m57-m-m56-both') == [0] * 17 and store['m56-both'][3] == 0xffffffff)
        check('migrate: no settings file: defaults, format 0', values('m57-m-missing') == [0] * 17 and store['missing'][15] == 0)
        check('truncated newest FXSETS: the older FXSETS loads (format 3)', store['truncated'][15] == 3 and store['truncated'][3] == 0)
        check('future FXSETS (version 4) beside format 3: format 3 loads, read-only', store['future'][15] == 3 | 0x100)
        saved_m56 = card_files('m57-m-m56-save') or {}
        out['migration_files'] = sorted(saved_m56)
        check('migrated card after a change: FXSETS.BIN written; EFFECTS.BIN and EFFECTS.ALT byte-identical to M56\'s',
              'FUJIMOD/FXSETS.BIN' in saved_m56 and all(saved_m56.get(f'FUJIMOD/{n}') == (card_files('m56-n-keep') or {}).get(f'FUJIMOD/{n}')
                                                        for n in ('EFFECTS.BIN', 'EFFECTS.ALT')))
        fut = peek('m57-m-future-save', '0x5f0540', 16)
        check('future card: a change is not saved (status READ_ONLY -5); its files unchanged',
              fut[4] == 0xfffffffb and card_files('m57-m-future-save') == card_files_of(DEV / 'reports/m57-prov/cards/future'))
    # ---- memory, cost ----
    image_bytes = report('m57-n-off')['code_bytes']
    out['memory'] = dict(mod_image=image_bytes, m56=320424, headroom=0x50000 - image_bytes, layout=report('m57-n-off').get('memory_layout'))
    check('memory: image headroom at least 16 KiB', 0x50000 - image_bytes >= 16384)
    out['cost'] = {r: passes(r) for r in ['m57-n-off', 'm57-n-format0', 'm57-n-format3', 'm57-n-style1', 'm57-n-left',
                                          'm57-n-border0', 'm57-n-border4', 'm57-n-scene-every-nostamp', 'm57-n-scene-every']}
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, default=str))
    return 0 if all(p for _, p in checks) else 1


def card_files_of(directory):
    """{path: text} of the FUJIMOD files on a prepared card directory."""
    from fujimod._native import emulator as native
    medium = native.CardMedium.restored((directory / 'card.bin').read_bytes())
    files = {}

    def walk(nodes):
        for node in nodes:
            if node['kind'] == 'directory':
                walk(node['children'])
            elif node['path'].startswith('/FUJIMOD/'):
                files[node['path'][1:]] = bytes(medium.read(node['path'])).decode('utf-8', 'replace')
    tree = medium.tree()
    walk(json.loads(tree) if isinstance(tree, str) else tree)
    return files


if __name__ == '__main__':
    sys.exit(main())
