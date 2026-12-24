# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 B-15 finder and ADC-control runs (X100T_M85_FRAMING.md) on the experimental runtime, build 10 (the reference;
it models the eye sensor, EYE:1, and the ADC-ladder controls the approved emulator lacks, B-19). Jobs go to
m60/qual80 as m85-fe-* (run with m59-experimental/m85/queue.sh). The runner saves a screenshot after every step (the
first active scanout: the finder's when an eye is present and the finder is selected). Plan: reports/m85-prov/
plan-m85-framing (the proposed default plus X100T_FRAMING=1); "-stock" jobs use the default plan (no framing hook).
Scene: framing_chart.py written as a 24-bit BMP, fed to the capture sensor (--sensor-scene) and as the picture.

  m85-fe-R[-stock]  IMAGE SIZE L ratio R (SHOOTING MENU 1 row 3; picker position: 32 0, 169 1, 11 2, 6524 3, 43 4,
                    54 5, 176 6, 235 7, 76 8), then an eye at the finder, the finder button pressed three times
                    (screens after each), a capture, the eye taken away
  m85-fe-controls   L 65:24 on the LCD: exposure compensation +1 and back, AE-L, manual focus with a focus-ring
                    step, AF-S, a capture

    python reports/m85_tools/framing_evf.py write
    python reports/m85_tools/framing_evf.py measure        (-> reports/m85-prov/framing/finder.json)

Measure: per step, the screenshot's size (720x480 LCD, 1024x768 finder) and its live-view area: the rows and columns
whose share of non-black pixels (luma > 6) is at least half (columns counted within those rows), so sparse
overlay text does not count. Expected finder
areas are the computed crops of the stock 3:2 window (0, 43, 1024, 682) with the M85 rounding rule (test_m85_framing).
Static only: no pixel of the saved JPEG is compared here (the finder's JPEGs are the LCD runs' pipeline)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import PROV  # noqa: E402  (installs the write guard)
from m85_tools import framing_chart  # noqa: E402

X = Path('<HOME>/Documents/Fuji-X100T/m59-experimental')
Q, SCENES = X / 'm60/qual80', X / 'm85/scenes'
D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
POSITIONS = {'32': 0, '169': 1, '11': 2, '6524': 3, '43': 4, '54': 5, '176': 6, '235': 7, '76': 8}
FRAMING_PLAN, DEFAULT_PLAN = 'm85-prov/plan-m85-framing', 'm84-prov/plan-m84-thumb-pb1'


def size(position):
    return [OK, 'R:50', D, D, OK, 'R:50'] + [D] * position + [OK, 'R:50', BACK, 'R:50', 'R:50']


def finder():
    return ['EYE:1', 'R:60'] + ['P:viewfinder_selector', 'R:60'] * 3 + ['SHOT', 'UNTILJPG:1:3000', 'EYE:0', 'R:60']


def controls():
    return ['S:exposure_compensation_dial:+1', 'R:30', 'S:exposure_compensation_dial:0', 'R:30', 'P:af_ae_lock_button',
            'R:30', 'S:focus_mode_selector:M', 'R:30', 'ROT:focus_ring:1', 'R:30', 'S:focus_mode_selector:S', 'R:30',
            'SHOT', 'UNTILJPG:1:3000']


def write():
    from PIL import Image
    SCENES.mkdir(parents=True, exist_ok=True)
    chart = SCENES / 'framing-chart.bmp'
    framing_chart.scene().save(chart)
    jobs = {f'm85-fe-{r}': (FRAMING_PLAN, size(p) + finder()) for r, p in POSITIONS.items()}
    jobs.update({f'm85-fe-{r}-stock': (DEFAULT_PLAN, size(POSITIONS[r]) + finder()) for r in ('6524', '43')})
    jobs['m85-fe-controls'] = (FRAMING_PLAN, size(POSITIONS['6524']) + controls())
    names = []
    for name, (plan, steps) in jobs.items():
        if (Q / name).exists():
            print('kept', name)
            continue
        files = dict(stage='G', plan=plan, apo='OFF', build='10', limit='3600 900',
                     args=f'--sensor-scene {chart.as_posix()}', steps=' '.join(['R:100', BACK, 'R:30'] + steps + ['SAVE']))
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        (SCENES / f'scene-{name}.bmp').write_bytes(chart.read_bytes())
        names.append(name)
    (X / 'm85/fe.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m85/fe.txt')


EVF = (0, 43, 1024, 682)
RATIOS = {'32': (3, 2), '169': (16, 9), '11': (1, 1), '6524': (65, 24), '43': (4, 3), '54': (5, 4), '176': (17, 6),
          '235': (47, 20), '76': (7, 6)}


# Stock's own finder entries for its three ratios (table 0x1469524, window 1): 3:2 the window, 16:9 margins 53/53,
# 1:1 its own window (80, 0, 864, 768) with left/right 48
STOCK_FINDER = {'32': (0, 43, 1024, 682), '169': (0, 96, 1024, 576), '11': (128, 0, 768, 768)}


def expected(ratio, window=EVF):
    if ratio in STOCK_FINDER:
        return STOCK_FINDER[ratio]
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
        return a.shape[::-1], None
    cols = np.nonzero(a[rows[0]:rows[-1] + 1].mean(0) >= 0.5)[0]       # columns within the live rows
    if not len(cols):
        return a.shape[::-1], None
    return a.shape[::-1], (int(cols[0]), int(rows[0]), int(cols[-1] - cols[0] + 1), int(rows[-1] - rows[0] + 1))


def measure():
    import json
    out = {}
    for d in sorted(Q.glob('m85-fe-*')):
        if not d.is_dir() or not (d / 'report.json').exists():
            continue
        r = json.loads((d / 'report.json').read_text())
        ratio = d.name.split('-')[2]
        rows = []
        for i, s in enumerate(r['steps']):
            png = d / (s.get('png') or '')
            size, live = area(png) if s.get('png') and png.exists() else (None, None)
            rows.append(dict(step=s['step'], size=size, live=live, failure=s.get('failure')))
        out[d.name] = dict(expected_finder=expected(ratio) if ratio in RATIOS else None, steps=rows)
    target = PROV / 'framing' / 'finder.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for name, o in out.items():
        print(name, 'expected finder', o['expected_finder'])
        for s in o['steps']:
            if s['step'] in ('EYE:1', 'P:viewfinder_selector', 'SHOT', 'EYE:0', 'UNTILJPG:1:3000') or s['failure'] not in (None, 'None'):
                print('   ', s['step'], s['size'], s['live'], s['failure'] if s['failure'] not in (None, 'None') else '')


if __name__ == '__main__':
    {'write': write, 'measure': measure}.get((sys.argv[1:] or [''])[0], lambda: sys.exit(__doc__))()
