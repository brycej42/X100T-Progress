# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 9 (X100T_M87_FRAMING.md): FRAMING STYLE on the LCD and in the finder, on experimental build 12 and the image with
every option (plan-m87-all-oz). Copied from M86's framing_matrix.py: its chart, its route, its live-area measure. The style and the
added ratio come from the card's settings file. Jobs go to m60/qual80 as m87-fr-STYLE-RATIO; run them with m87/pool.sh.

Steps: IMAGE QUALITY FINE+RAW, live view (LCD), a half-press held, a capture, playback, back, an eye at the finder and the selector
(EVF), a half-press in the finder, the eye away, live view again (LCD), SAVE.

The matrix run: LINE and OFF at all six added ratios, SEMI-TRANSPARENT at 65:24, 4:3 and 7:6, BLACK at 65:24 and 4:3.

Checks (summary): the JPEG, RAF and playback screen are the same for every style; BLACK's live areas are M85's crops; LINE, SEMI-TRANSPARENT
and OFF leave the whole live area, and their screens differ from OFF's only outside the picture.

    python reports/m87_tools/framing_runs.py write | summary    (-> reports/m87-prov/framing/matrix.json)"""
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools import framing_matrix as M  # noqa: E402
from m66_tools.conv_effects import fxsets  # noqa: E402

X = DEV.parents[2] / 'm59-experimental'
Q, SCENES = X / 'm60/qual80', X / 'm87/scenes'
ROLL = 'm87-fr-roll-6524'           # LINE at 65:24 with a 24-frame roll loaded: FILM ROLL's frame counter on both displays
STYLES = {'black': 0, 'line': 1, 'semi': 2, 'off': 3}
ASPECTS = {'6524': 1, '43': 2, '54': 3, '176': 4, '235': 5, '76': 6}
D, OK, BACK = M.D, M.OK, M.BACK
STEPS = ['R:100', BACK, 'R:30', OK, 'R:50', D, D, D, OK, 'R:50', D, D, OK, 'R:50', BACK, 'R:50', 'R:60', 'P:shutter_button:half:150', 'R:30',
         'SHOT', 'UNTILJPG:1:3000', 'R:60', 'P:playback_button', 'R:80', 'P:playback_button', 'R:62', 'EYE:1', 'R:60',
         'P:viewfinder_selector', 'R:61', 'P:shutter_button:half:151', 'R:31', 'EYE:0', 'R:63', 'SAVE']


def settings(style, aspect, roll=False):
    b = bytearray(fxsets({}))
    struct.pack_into('<I', b, 452, aspect)
    b[456 + 4] = style
    if roll:
        b[456 + 5], b[456 + 10] = 1, 1          # OPT_ROLL_LENGTH 24, OPT_ROLL_STATE active
    struct.pack_into('<I', b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def write():
    (PROV / 'framing').mkdir(parents=True, exist_ok=True)
    SCENES.mkdir(parents=True, exist_ok=True)
    chart = (X / 'm86/scenes/framing-chart.bmp').read_bytes()
    (SCENES / 'framing-chart.bmp').write_bytes(chart)
    names = []
    for ratio, aspect, style, value in [('6524', 1, 'roll', 1)] + [(r, a, s, v) for r, a in ASPECTS.items() for s, v in STYLES.items()]:
            n = f'm87-fr-{style}-{ratio}'
            if (Q / n).exists():
                print('kept', n)
                continue
            fx = PROV / 'framing' / f'{n}-FXSETS.BIN'
            fx.write_bytes(settings(value, aspect, style == 'roll'))
            files = dict(stage='G', plan='m87-prov/plan-m87-all-oz', apo='OFF', build='12', limit='3600 900', steps=' '.join(STEPS),
                         args=f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()} --sensor-scene {(SCENES / "framing-chart.bmp").as_posix()}')
            for kind, text in files.items():
                (Q / f'{n}-{kind}.txt').write_bytes(f'{text}\n'.encode())
            (SCENES / f'scene-{n}.bmp').write_bytes(chart)
            names.append(n)
    (X / 'm87/fr.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m87/fr.txt')


def screens(n):
    """step -> the screen then showing (the runner writes a picture only when it changed)."""
    r = json.loads((Q / n / 'report.json').read_text())
    out, last = {}, None
    for s in r['steps']:
        png = Q / n / (s.get('png') or '')
        if s.get('png') and png.exists():
            last = png
        out.setdefault(s['step'], last)
    return r, dict(lcd=out['R:60'], lcd_half=out['P:shutter_button:half:150'], playback=out['R:80'], evf=out['R:61'],
                   evf_half=out['P:shutter_button:half:151'], lcd_again=out['R:63'])


def outside(a, b, window):
    """Share of pixels that differ inside and outside the picture's window (more than 6 of 255 in any channel)."""
    d = np.abs(np.asarray(Image.open(a).convert('RGB'), np.int16) - np.asarray(Image.open(b).convert('RGB'), np.int16)).max(axis=2) > 6
    x, y, w, h = window
    inner = d[y:y + h, x:x + w]
    return dict(inside=int(inner.sum()), outside=int(d.sum() - inner.sum()))


def summary():
    out = {}
    for ratio in ASPECTS:
        row = {}
        for style in STYLES:
            n = f'm87-fr-{style}-{ratio}'
            if not (Q / n / 'report.json').exists():
                row[style] = 'missing'
                continue
            r, shown = screens(n)
            files = {p.suffix: M.sha_untimed(p) for p in sorted((Q / n).glob('**/DSCF*')) if p.suffix in ('.JPG', '.RAF')}
            row[style] = dict(error=r.get('error'), files=files, live={k: M.area(v)[1] for k, v in shown.items()},
                              shown={k: v.name for k, v in shown.items()})
        have = [s for s in STYLES if isinstance(row[s], dict)]      # BLACK is M86's full matrix; here it runs for 65:24 and 4:3 only
        if 'off' in have and len(have) > 1:
            lcd, evf = M.expected(ratio, M.LCD), M.expected(ratio, M.EVF)
            row['same_files'] = len({json.dumps(row[s]['files'], sort_keys=True) for s in have}) == 1
            row['same_playback'] = len({M.sha(Q / f'm87-fr-{s}-{ratio}' / row[s]['shown']['playback']) for s in have}) == 1
            row['expected'] = dict(lcd=lcd, evf=evf)
            row['against_off'] = {s: {k: outside(Q / f'm87-fr-{s}-{ratio}' / row[s]['shown'][k], Q / f'm87-fr-off-{ratio}' / row['off']['shown'][k],
                                                 lcd if Image.open(Q / f'm87-fr-off-{ratio}' / row['off']['shown'][k]).width == 720 else evf)
                                      for k in ('lcd', 'lcd_half', 'evf', 'evf_half', 'lcd_again')} for s in have if s != 'off'}
        out[ratio] = row
    (PROV / 'framing/matrix.json').write_bytes((json.dumps(out, indent=1) + '\n').encode())
    for ratio, row in out.items():
        print(ratio, row.get('same_files'), row.get('same_playback'), row.get('expected'))
        for style in STYLES:
            print('  ', style, row[style] if isinstance(row[style], str) else (row[style]['error'], row[style]['live']), (row.get('against_off') or {}).get(style))


if __name__ == '__main__':
    {'write': write, 'summary': summary}[sys.argv[1]]()
