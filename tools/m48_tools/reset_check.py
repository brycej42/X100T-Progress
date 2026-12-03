# SPDX-License-Identifier: GPL-2.0-or-later
"""M48: FILM EFFECTS RESET results, from the reset and reset-b stages (reports/m48_tools/runs.py).
- m48-reset-cancel: CANCEL changes nothing: the chart equals m48-all-effects (same values), no reset counted.
- m48-reset-back: BACK inside the dialog changes nothing and the page and menu are left normally.
- m48-reset-ok: OK resets: the chart equals m47-chart-off, one reset counted, the live values are all 0.
- m48-reset-stock: stock SHOOTING MENU RESET with every effect set: no FILM EFFECTS reset is counted and the chart still
  equals m48-all-effects.
- m48-reset-restart: after restart from m48-reset-ok's saved card the live values are still 0 and the chart is effects
  off; m48-reset-restart-c3: selecting C3 (saved before the reset) brings back every effect.
Counters (STATE + 0xb60): dialogs opened, FILM EFFECTS resets, other confirmations passed to stock, texts replaced.
Emulator evidence only; no camera.
Usage: python reports/m48_tools/reset_check.py [--json OUT]"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
COUNTERS, VALUES = '0x5f0b60', '0x5f0500'      # STATE + 0xb60, and the eight live effect values (STATE + 0x500)


def digest(run):
    """SHA-256 of the decoded image (Y, Cb, Cr planes): the comparisons are of pixels. The files also differ outside the
    image data between drives (EXIF, the thumbnail). A run started from a saved card also holds that card's photos."""
    from PIL import Image
    import numpy as np
    shots = sorted((RUNS / run).glob('DSCF*.JPG'))     # the run's own shot is the newest: a restored card keeps older ones
    if not shots:
        return None
    path = shots[-1]
    im = Image.open(path)
    im.draft('YCbCr', im.size)
    return hashlib.sha256(np.ascontiguousarray(np.asarray(im.convert('YCbCr'))).tobytes()).hexdigest()


def counters(run):
    data = json.loads((RUNS / run / 'run.json').read_text())
    words = struct.unpack('<32I', bytes.fromhex(data['peek'][COUNTERS]))
    return dict(dialogs=words[0], resets=words[1], stock_passes=words[2], texts=words[3],
                values=list(struct.unpack('<8I', bytes.fromhex(data['peek'][VALUES]))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    effects, off = digest('m48-all-effects'), digest('m47-chart-off')
    checks, out = [], {}
    for run in ('m48-reset-cancel', 'm48-reset-back', 'm48-reset-ok', 'm48-reset-stock', 'm48-reset-restart', 'm48-reset-restart-c3'):
        if not (RUNS / run / 'run.json').exists():
            out[run] = None
            checks.append((run + ' ran', False))
            continue
        out[run] = dict(jpeg=digest(run), **counters(run))
    c, ok, stock, restart = (out.get(r) for r in ('m48-reset-cancel', 'm48-reset-ok', 'm48-reset-stock', 'm48-reset-restart'))
    if c:
        checks += [('cancel: chart equals all effects', c['jpeg'] == effects), ('cancel: no reset', c['resets'] == 0),
                   ('cancel: dialog opened', c['dialogs'] == 1), ('cancel: texts replaced', c['texts'] > 0),
                   ('cancel: live values kept', c['values'] == [2, 1, 4, 0, 2, 2, 2, 3])]
    back = out.get('m48-reset-back')
    if back:
        checks += [('back: chart equals all effects', back['jpeg'] == effects), ('back: no reset', back['resets'] == 0),
                   ('back: live values kept', back['values'] == [2, 1, 4, 0, 2, 2, 2, 3])]
    if ok:
        checks += [('ok: chart equals effects off', ok['jpeg'] == off), ('ok: one reset', ok['resets'] == 1),
                   ('ok: dialog opened once', ok['dialogs'] == 1), ('ok: live values all 0', ok['values'] == [0] * 8)]
    if stock:
        checks += [('stock reset: chart equals all effects', stock['jpeg'] == effects),
                   ('stock reset: no FILM EFFECTS reset', stock['resets'] == 0 and stock['dialogs'] == 0),
                   ('stock reset: live values kept', stock['values'] == [2, 1, 4, 0, 2, 2, 2, 3])]
    c3 = out.get('m48-reset-restart-c3')
    if restart:
        checks += [('restart: chart equals effects off', restart['jpeg'] == off), ('restart: no reset', restart['resets'] == 0),
                   ('restart: live values 0 before C3', restart['values'] == [0] * 8)]
    if c3:
        checks += [('restart: C3 restores all effects', c3['jpeg'] == effects),
                   ('restart: C3 values', c3['values'] == [2, 1, 4, 0, 2, 2, 2, 3])]
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = {name: passed for name, passed in checks}
    out['references'] = dict(all_effects=effects, effects_off=off)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
