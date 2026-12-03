# SPDX-License-Identifier: GPL-2.0-or-later
"""M49: the native recipe library's recorded behavior, from the library, manual and restart stages
(reports/m49_tools/runs.py). Images are compared on decoded pixels (Y, Cb, Cr), the newest JPEG of each run; RAFs on
their CFA data (M45's offsets, reports/m47_tools/raw.raf_parts). Counters: x100t_fx_library at STATE + 0x2600, live
effect values at STATE + 0x500 (read with --peek, read only). Emulator evidence only; no camera.
Usage: python reports/m49_tools/library_check.py [--json OUT]"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m47_tools.raw import raf_parts  # noqa: E402

RUNS = DEV / 'reports/custom-run'
FIELDS = ('listed', 'loaded', 'refused', 'partial', 'beyond', 'applied', 'apply_refused', 'last', 'stage', 'seen',
          'ignored', 'listing', 'rows')
EVERY = [2, 1, 4, 2, 2, 2, 2, 7]
CC = [0, 0, 2, 0, 2, 1, 0, 0]
ACROS = [2, 1, 0, 0, 0, 0, 0, 0]


def pixels(run):
    from PIL import Image
    import numpy as np
    shots = sorted((RUNS / run).glob('DSCF*.JPG'))
    if not shots:
        return None
    im = Image.open(shots[-1])
    im.draft('YCbCr', im.size)
    return hashlib.sha256(np.ascontiguousarray(np.asarray(im.convert('YCbCr'))).tobytes()).hexdigest()


def cfa(run):
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    return hashlib.sha256(raf_parts(raws[-1])['cfa_data']).hexdigest() if raws else None


def report(run):
    path = RUNS / run / 'run.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    out = dict(pixels=pixels(run), cfa=cfa(run), film=(data.get('shots') or [{}])[-1].get('modes', {}).get('fsim'))
    peek = data.get('peek', {})
    if '0x5f2600' in peek:
        out.update(zip(FIELDS, struct.unpack('<13I', bytes.fromhex(peek['0x5f2600'])[:52])))
    if '0x5f0500' in peek:
        out['values'] = list(struct.unpack('<8I', bytes.fromhex(peek['0x5f0500'])))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    names = ['m49-lib-browse', 'm49-lib-cc', 'm49-lib-acros', 'm49-lib-card', 'm49-lib-velvia', 'm49-lib-every',
             'm49-lib-every-raw', 'm49-lib-persist', 'm49-lib-restart', 'm49-lib-empty', 'm49-lib-many', 'm49-lib-c2',
             'm49-lib-reset', 'm49-manual-cc', 'm49-manual-acros', 'm49-manual-every', 'm49-manual-every-raw', 'm49-manual-card']
    r = {n: report(n) for n in names}
    off = pixels('m47-chart-off')
    checks = []

    def check(name, condition):
        checks.append((name, bool(condition)))

    for n in names:
        check(n + ' ran', r[n] is not None)
    if all(r.values()):
        library = dict(listed=15, loaded=10, refused=4, partial=1, beyond=0, rows=10)
        for n in ('m49-lib-browse', 'm49-lib-cc', 'm49-lib-every', 'm49-lib-restart'):
            check(n + ': card listing (15 listed, 10 loaded, 4 refused, 1 partial)', all(r[n][k] == v for k, v in library.items()))
        b = r['m49-lib-browse']
        check('browse: nothing applied, values unchanged, chart = effects off', b['applied'] == 0 and b['values'] == [0] * 8 and b['pixels'] == off)
        check('cc: applied position 2, values and film', r['m49-lib-cc']['last'] == 2 and r['m49-lib-cc']['values'] == CC and r['m49-lib-cc']['film'] == 13)
        check('cc: chart = the same settings by hand', r['m49-lib-cc']['pixels'] == r['m49-manual-cc']['pixels'])
        check('acros (added film): values, film 20, chart = by hand', r['m49-lib-acros']['values'] == ACROS and r['m49-lib-acros']['film'] == 20
              and r['m49-lib-acros']['pixels'] == r['m49-manual-acros']['pixels'])
        check('card film: applied, film 24 (card ID 200)', r['m49-lib-card']['applied'] == 1 and r['m49-lib-card']['film'] == 24)
        check('card film: chart = card film 200 chosen by hand', r['m49-lib-card']['pixels'] == r['m49-manual-card']['pixels'])
        check('hidden film: applied, film 3 (Velvia, hidden on this card)', r['m49-lib-velvia']['applied'] == 1 and r['m49-lib-velvia']['film'] == 3)
        e = r['m49-lib-every']
        check('every effect: values, film 14, chart = by hand', e['values'] == EVERY and e['film'] == 14 and e['pixels'] == r['m49-manual-every']['pixels'])
        er, mr = r['m49-lib-every-raw'], r['m49-manual-every-raw']
        check('RAW+JPEG: JPEG = by hand, CFA = by hand', er['pixels'] == mr['pixels'] and er['cfa'] is not None and er['cfa'] == mr['cfa'])
        check('restart: values kept, film 14, chart = before restart', r['m49-lib-restart']['values'] == EVERY and r['m49-lib-restart']['film'] == 14
              and r['m49-lib-restart']['pixels'] == r['m49-lib-persist']['pixels'] == e['pixels'])
        m = r['m49-lib-empty']
        check('empty card: nothing listed, no row, chart = effects off', m['listed'] == 0 and m['rows'] == 0 and m['pixels'] == off)
        y = r['m49-lib-many']
        check('40 recipes: 32 listed and loaded, 8 beyond, last row applies', y['listed'] == 32 and y['loaded'] == 32 and y['beyond'] == 8
              and y['rows'] == 32 and y['last'] == 32)
        check('C2 (favorite B_CC.JSN) recall = the browser apply', r['m49-lib-c2']['values'] == CC and r['m49-lib-c2']['film'] == 13
              and r['m49-lib-c2']['pixels'] == r['m49-lib-cc']['pixels'] and r['m49-lib-c2']['applied'] == 0)
        check('FILM EFFECTS RESET after a recipe: effects 0, film kept', r['m49-lib-reset']['values'] == [0] * 8 and r['m49-lib-reset']['film'] == 14)
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out = dict(runs=r, checks=dict(checks), effects_off=off)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
