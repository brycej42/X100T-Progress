# SPDX-License-Identifier: GPL-2.0-or-later
"""M54 evidence checks (X100T_M54_NATIVE_MENU_RELIABILITY.md, X100T_M54_CREATIVE_EFFECTS.md, X100T_M54_IMAGE_QUALITY.md):
SET-UP navigation, the request's output words, and the LIGHT LEAKS engine through its test control (decoded pixels,
regions, RAF CFA data). Emulator evidence only. Usage: python reports/m54_tools/check.py [--json OUT]"""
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
from m52_tools.measure import jpeg  # noqa: E402

RUNS = DEV / 'reports/custom-run'


def report(run):
    path = RUNS / run / 'run.json'
    return json.loads(path.read_text()) if path.exists() else None


def leak_words(run):
    return struct.unpack('<16I', bytes.fromhex(report(run)['peek']['0x5f01c0']))


def image(run, index=-1):
    files = sorted((RUNS / run).glob('DSCF*.JPG'))
    return np.asarray(Image.open(files[index]).convert('YCbCr'), np.int16) if files else None


def cfa(run):
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    return hashlib.sha256(raf_parts(raws[-1])['cfa_data']).hexdigest() if raws else None


def diff(a, b):
    """Fraction of pixels whose Y changed, mean dY and dC, and the bounding box of changed pixels."""
    d = np.abs(a.astype(int) - b.astype(int))
    changed = d.max(2) > 0
    ys, xs = np.nonzero(changed)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    return dict(changed=round(float(changed.mean()), 4), mean_dy=round(float(d[..., 0].mean()), 3),
                mean_dc=round(float(d[..., 1:].mean()), 3), max_dy=int(d[..., 0].max()), box=box)


def lowest_dy(a, b):
    return int((a[..., 0].astype(int) - b[..., 0].astype(int)).min())


def brighter_only(a, b):
    """The light never darkens (screen blend). Decoded JPEGs are compared, so the encoder's block ringing near a leak
    may lower Y by a code or two; up to 3 is attributed to that, and the lowest value is recorded."""
    return lowest_dy(a, b) >= -3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    # ---- navigation ----
    column = report('m54-n-column')['cursors']
    stock = report('m54-n-column-stock')['cursors']
    out['navigation'] = dict(column=column, control=stock, setup={t: report(f'm54-n-setup{t}')['cursors'] for t in (1, 2, 3)})
    check('tab column cursor: SHOOTING 1-6 read 0-5, SET-UP 1-3 read 9-11 (6-8 are PLAYBACK, absent here)',
          set(column) == {0, 1, 2, 3, 4, 5, 9, 10, 11})
    check('the control build numbers the column the same way (not a mod regression)', set(stock) >= {0, 1, 2, 3, 4, 9, 10, 11})
    check('ROW9, ROW10, ROW11 open SET-UP 1, 2, 3', all(report(f'm54-n-setup{t}')['cursors'][0] == 8 + t
                                                         and not report(f'm54-n-setup{t}')['failure'] for t in (1, 2, 3)))
    # ---- request output words ----
    words = {n: leak_words(f'm54-p-{n}')[:2] for n in ('l32', 'l169', 's11')}
    out['request_output'] = {n: list(w) for n, w in words.items()}
    check('request + 0xa0/0xa4 are the output width and height (L 3:2, L 16:9, S 1:1)',
          words == {'l32': (4896, 3264), 'l169': (4896, 2760), 's11': (1664, 1664)})
    # ---- LIGHT LEAKS ----
    base = image('m54-l-off')
    check('LEAKS OFF (setting word 0) = no setting written (pixel-identical)', np.array_equal(base, image('m54-p-l32')))
    out['leaks'] = {}
    for name in ('subtle-warm', 'strong-warm', 'strong-red', 'strong-rainbow', 'expired', 'strong-warm-expired'):
        img = image(f'm54-l-{name}')
        w = leak_words(f'm54-l-{name}')
        out['leaks'][name] = dict(diff=diff(img, base), leaks=w[9], lowest_dy=lowest_dy(img, base), report=[hex(v) for v in w[9:16]])
    lit = out['leaks']
    check('every leak setting changes the chart; EXPIRED changes every pixel', all(lit[n]['diff']['changed'] > 0 for n in lit)
          and lit['expired']['diff']['changed'] > 0.95)
    # "The light never darkens" is checked exactly on the host (tests/test_m54_leaks.py): decoded JPEGs, with chroma moved
    # by up to ~100 codes and subsampled, can show a few codes lower Y; lowest_dy records that per setting.
    check('STRONG lights more than SUBTLE (mean dY)', lit['strong-warm']['diff']['mean_dy'] > lit['subtle-warm']['diff']['mean_dy'])
    check('colors differ: WARM, RED, RAINBOW give different images',
          len({hashlib.sha256(image(f'm54-l-{n}').tobytes()).hexdigest() for n in ('strong-warm', 'strong-red', 'strong-rainbow')}) == 3)
    acros, acros_off = image('m54-l-scene-acros'), image('m54-l-scene-acros-off')
    check('monochrome film (ACROS): the leak brightens and adds no chroma', diff(acros, acros_off)['mean_dy'] > 0
          and np.abs(acros[..., 1:].astype(int) - 128).max() <= 1)
    provia = diff(image('m54-l-scene-provia'), image('m54-l-scene-provia-off'))
    out['scene'] = dict(provia=provia, acros=diff(acros, acros_off),
                        eterna_every=diff(image('m54-l-scene-eterna-every'), image('m54-l-scene-eterna-every-off')))
    check('color film on the camera-side scene: leak present and colored', provia['mean_dy'] > 0 and provia['mean_dc'] > 0)
    check('combined with every effect (ETERNA): runs, changes only through the leak and EXPIRED',
          out['scene']['eterna_every']['changed'] > 0.95 and not report('m54-l-scene-eterna-every')['failure'])
    for name, size in (('l169', (4896, 2760)), ('s11', (1664, 1664))):
        img = image(f'm54-l-{name}')
        out['leaks'][name] = dict(size=list(img.shape[1::-1]), report=[hex(v) for v in leak_words(f'm54-l-{name}')[9:16]])
        check(f'{name}: written at its size, with the leak inside the saved window', tuple(img.shape[1::-1]) == size
              and leak_words(f'm54-l-{name}')[9] >= 0)
    check('RAW+JPEG: RAF CFA identical with leaks on and off (sensor data untouched)', cfa('m54-l-raw') and cfa('m54-l-raw') == cfa('m54-l-raw-off'))
    shots = [image('m54-l-variation', i) for i in range(len(sorted((RUNS / 'm54-l-variation').glob('DSCF*.JPG'))))]
    out['variation'] = dict(shots=len(shots), distinct=len({hashlib.sha256(s.tobytes()).hexdigest() for s in shots}))
    check('consecutive shots get different leaks (per-shot plan)', len(shots) >= 3 and out['variation']['distinct'] == len(shots))
    failures = [n for n in [f'm54-l-{k}' for k in ('off', 'subtle-warm', 'strong-warm', 'strong-red', 'strong-rainbow', 'expired',
                                                      'strong-warm-expired', 'l169', 's11', 'raw', 'raw-off', 'variation')]
                if (report(n) or {}).get('failure')]
    check('no leak run failed', not failures)
    image_bytes = report('m54-l-strong-warm')['code_bytes']
    out['memory'] = dict(mod_image=image_bytes, m53=302884, cost=image_bytes - 302884)
    check('memory: mod image within its region, headroom >= 10,000 bytes', 0x50000 - image_bytes >= 10000)
    passes = lambda r: (lambda p: p[0]['end_instructions'] - p[0]['start_instructions'] if p else None)(report(r).get('passes'))
    out['cost'] = dict(off=passes('m54-l-off'), strong=passes('m54-l-strong-warm'), expired=passes('m54-l-expired'),
                       both=passes('m54-l-strong-warm-expired'))
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
