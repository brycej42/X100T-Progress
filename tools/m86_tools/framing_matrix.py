# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 6 (X100T_M86_FRAMING_PROMOTION.md): framing on and off on experimental builds 10 and 11, every IMAGE
SIZE ratio, FINE+RAW. Jobs go to m60/qual80 as m86-fm-bBB-P-R (P: f framing plan, d default plan, and on build 10 also o the -Oz plan and z
-Oz with framing, section 8; R the ratio key);
run with m59-experimental/m86/queue.sh. Scene: M85's calibrated framing chart (--sensor-scene, and the picture).

Steps per job: IMAGE SIZE L at the ratio and IMAGE QUALITY FINE+RAW in one SHOOTING MENU 1 visit (rows 2 and 3), back to
live view (LCD screen), a half-press held 150 M instructions (the LCD screen after it), a capture until the JPEG is written, playback (the picture's geometry), back,
an eye at the finder, the viewfinder selector (EVF screen; the finder starts on OVF, M85), a half-press in the
finder, the eye away, SAVE.

Promotion checks (summary):
  * the saved JPEG and RAF are byte-identical between framing and default, per build and ratio (framing never changes
    pixels, RAW, exposure, metadata or AF data: all are inside those bytes);
  * the playback screen is identical between framing and default (playback geometry);
  * the LCD and EVF live areas: the default plan's equal stock's for stock ratios; the framing plan's match the ratio's
    computed crop (M85's rule) within the stock tolerance measured on stock's own ratios;
  * build 11 reproduces build 10 (outcome, JPEG, RAF and screens).

    python reports/m86_tools/framing_matrix.py write
    python reports/m86_tools/framing_matrix.py summary    (-> reports/m86-prov/framing/matrix.json)"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools import framing_chart  # noqa: E402

X = DEV.parents[2] / 'm59-experimental'
Q, SCENES = X / 'm60/qual80', X / 'm86/scenes'
D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
POSITIONS = {'32': 0, '169': 1, '11': 2, '6524': 3, '43': 4, '54': 5, '176': 6, '235': 7, '76': 8}
RATIOS = {'32': (3, 2), '169': (16, 9), '11': (1, 1), '6524': (65, 24), '43': (4, 3), '54': (5, 4), '176': (17, 6),
          '235': (47, 20), '76': (7, 6)}
PLANS = {'f': 'm85-prov/plan-m85-framing', 'd': 'm84-prov/plan-m84-thumb-pb1', 'o': 'm86-prov/plan-m86-oz',
         'z': 'm86-prov/plan-m86-oz-framing'}
BUILD_PLANS = {'10': 'fdoz', '11': 'fd'}       # section 8: -Oz (o) and -Oz with framing (z) on build 10
LCD, EVF = (0, 0, 720, 480), (0, 43, 1024, 682)
STOCK = {'lcd': {'32': LCD, '169': (0, 37, 720, 405), '11': (120, 0, 480, 480)},
         'evf': {'32': EVF, '169': (0, 96, 1024, 576), '11': (128, 0, 768, 768)}}


def steps(position):
    menu = [OK, 'R:50', D, D, OK, 'R:50'] + [D] * position + [OK, 'R:50', D, OK, 'R:50', D, D, OK, 'R:50', BACK, 'R:50']
    return (['R:100', BACK, 'R:30'] + menu + ['R:60', 'P:shutter_button:half:150', 'R:30', 'SHOT',
            'UNTILJPG:1:3000', 'R:60', 'P:playback_button', 'R:80', 'P:playback_button', 'R:60', 'EYE:1', 'R:60',
            'P:viewfinder_selector', 'R:61', 'P:shutter_button:half:151', 'R:31', 'EYE:0', 'R:60', 'SAVE'])


def name(build, plan, ratio):
    return f'm86-fm-b{build}-{plan}-{ratio}'


def write():
    SCENES.mkdir(parents=True, exist_ok=True)
    chart = SCENES / 'framing-chart.bmp'
    if not chart.exists():
        framing_chart.scene().save(chart)
    names = []
    for build, plans in BUILD_PLANS.items():
        for plan in plans:
            for ratio, position in POSITIONS.items():
                n = name(build, plan, ratio)
                if (Q / n).exists():
                    print('kept', n)
                    continue
                files = dict(stage='G', plan=PLANS[plan], apo='OFF', build=build, limit='3600 900',
                             args=f'--sensor-scene {chart.as_posix()}', steps=' '.join(steps(position)))
                for kind, text in files.items():
                    (Q / f'{n}-{kind}.txt').write_bytes(f'{text}\n'.encode())
                (SCENES / f'scene-{n}.bmp').write_bytes(chart.read_bytes())
                names.append(n)
    (X / 'm86/fm.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m86/fm.txt')


def expected(ratio, window):
    x, y, w, h = window
    rw, rh = RATIOS[ratio]
    if w * rh > h * rw:
        v = (h * rw + rh - 1) // rh
        return (x + (w - v) // 2, y, v, h)
    v = (w * rh + rw - 1) // rw
    return (x, y + (h - v) // 2, w, v)


def area(png):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert('L')) > 6
    rows = np.nonzero(a.mean(1) >= 0.5)[0]
    if not len(rows):
        return list(a.shape[::-1]), None
    cols = np.nonzero(a[rows[0]:rows[-1] + 1].mean(0) >= 0.5)[0]
    if not len(cols):
        return list(a.shape[::-1]), None
    return list(a.shape[::-1]), [int(cols[0]), int(rows[0]), int(cols[-1] - cols[0] + 1), int(rows[-1] - rows[0] + 1)]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# Exif and RAF capture times ('YYYY:MM:DD hh:mm:ss'); the emulated clock can cross a second between two runs.
STAMP = re.compile(rb'\d{4}:\d\d:\d\d \d\d:\d\d:\d\d')


def sha_untimed(path):
    return hashlib.sha256(STAMP.sub(b'0000:00:00 00:00:00', Path(path).read_bytes())).hexdigest()


def one(n):
    d = Q / n
    sup = Q / f'{n}.supervisor'
    lines = sup.read_text().strip().splitlines() if sup.exists() else []
    if not (d / 'report.json').exists() or not lines:
        return dict(missing=True, supervisor=lines[-1] if lines else None)
    r = json.loads((d / 'report.json').read_text())
    # The runner writes a screenshot only when the screen changed: each step shows the latest one at or before it.
    shots, last = {}, None
    for s in r['steps']:
        png = d / (s.get('png') or '')
        if s.get('png') and png.exists():
            last = dict(sha=sha(png)[:16], **dict(zip(('size', 'live'), area(png))))
        if last:
            shots.setdefault(s['step'], []).append(last)
    found = [p for p in sorted(d.glob('**/DSCF*')) if p.suffix in ('.JPG', '.RAF')]
    files, untimed = {p.name: sha(p) for p in found}, {p.name: sha_untimed(p) for p in found}
    return dict(error=r.get('error'), supervisor=lines[-1] if lines else None, files=files, untimed=untimed,
                lcd=shots.get('R:60', [{}])[0], half=shots.get('P:shutter_button:half:150', [{}])[0],
                playback=shots.get('R:80', [{}])[0], evf=shots.get('R:61', [{}])[0],
                evf_half=shots.get('P:shutter_button:half:151', [{}])[0],
                steps=len(r['steps']))


def summary():
    result, checks = {}, {}
    for build, plans in BUILD_PLANS.items():
        for plan in plans:
            for ratio in POSITIONS:
                result[name(build, plan, ratio)] = one(name(build, plan, ratio))
    for build in ('10', '11'):
        for ratio in POSITIONS:
            f, d = result[name(build, 'f', ratio)], result[name(build, 'd', ratio)]
            if f.get('missing') or d.get('missing'):
                checks[f'b{build}-{ratio}'] = dict(missing=True)
                continue
            exp_lcd = STOCK['lcd'].get(ratio) or expected(ratio, LCD)
            exp_evf = STOCK['evf'].get(ratio) or expected(ratio, EVF)
            checks[f'b{build}-{ratio}'] = dict(
                files_equal=bool(f['files']) and f['files'] == d['files'], files=sorted(f['files']),
                files_equal_except_time=bool(f['files']) and f['untimed'] == d['untimed'],
                playback_equal=f['playback'].get('sha') == d['playback'].get('sha'),
                expected_lcd=exp_lcd, lcd_framing=f['lcd'].get('live'), lcd_default=d['lcd'].get('live'),
                half_framing=f['half'].get('live'),
                expected_evf=exp_evf, evf_framing=f['evf'].get('live'), evf_default=d['evf'].get('live'),
                evf_size=f['evf'].get('size'), evf_half_framing=f['evf_half'].get('live'))
    for ratio in POSITIONS:
        for oz, base in (('o', 'd'), ('z', 'f')):
            a, b = result[name('10', oz, ratio)], result[name('10', base, ratio)]
            if a.get('missing') or b.get('missing'):
                continue
            checks[f'oz-{oz}-vs-{base}-{ratio}'] = dict(
                files_equal=a['files'] == b['files'], files_equal_except_time=bool(a['files']) and a['untimed'] == b['untimed'],
                screens_equal=all(a[k].get('sha') == b[k].get('sha') for k in ('lcd', 'half', 'playback', 'evf', 'evf_half')))
    for ratio in POSITIONS:
        for plan in 'fd':
            a, b = result[name('10', plan, ratio)], result[name('11', plan, ratio)]
            if a.get('missing') or b.get('missing'):
                continue
            checks.setdefault(f'b11-vs-b10-{plan}-{ratio}', dict(
                files_equal=a['files'] == b['files'], files_equal_except_time=bool(a['files']) and a['untimed'] == b['untimed'],
                screens_equal=all(a[k].get('sha') == b[k].get('sha') for k in ('lcd', 'half', 'playback', 'evf', 'evf_half'))))
    target = PROV / 'framing' / 'matrix.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((json.dumps(dict(runs=result, checks=checks), indent=1) + '\n').encode())
    for k, v in checks.items():
        print(k, json.dumps(v)[:330])


if __name__ == '__main__':
    {'write': write, 'summary': summary}[sys.argv[1]]()
