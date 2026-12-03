# SPDX-License-Identifier: GPL-2.0-or-later
"""M48: each optimized-clarity run against its M47 counterpart (reports/custom-run/m47-*), file for file, plus the
clarity pass's board instructions and ticks. The camera-side scene has no M47 run; its OFF and +5 shots are compared
with each other (luma moved, chroma untouched) and the arithmetic is covered by tests/test_m48_clarity_host.py.
Emulator evidence only; no camera.
Usage: python reports/m48_tools/compare.py [--json OUT]"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
PAIRS = [(f'm48-clarity-{n}', f'm47-clarity-{n}') for n in ('0', 'plus2', 'plus5', 'minus3', 'minus5')]
PAIRS += [('m48-all-effects', 'm47-all-effects'), ('m48-raw-L-3x2-clarity', 'm47-raw-L-3x2-clarity'),
          ('m48-raw-S-1x1-clarity', 'm47-raw-S-1x1-clarity')]
KINDS = ('DSCF0001.JPG', 'DSCF0001.RAF')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def pass_cost(run):
    data = json.loads((RUNS / run / 'run.json').read_text())
    passes = data.get('passes') or []
    if not passes:
        return None
    p = passes[0]
    return dict(instructions=p['end_instructions'] - p['start_instructions'], ticks=p['end_ticks'] - p['start_ticks'])


def scene():
    from PIL import Image
    import numpy as np
    off, plus = (RUNS / name / 'DSCF0001.JPG' for name in ('m48-scene-off', 'm48-scene-clarity-plus5'))
    if not (off.exists() and plus.exists()):
        return None
    planes = []
    for path in (off, plus):
        im = Image.open(path)
        im.draft('YCbCr', im.size)
        planes.append(np.asarray(im.convert('YCbCr')).astype(int))
    d = planes[1] - planes[0]
    return dict(luma_changed=int((d[..., 0] != 0).sum()), luma_max=int(abs(d[..., 0]).max()),
                chroma_max=int(abs(d[..., 1:]).max()), pixels=int(d[..., 0].size),
                off=digest(off), plus5=digest(plus), cost_off=pass_cost('m48-scene-off'),
                cost_plus5=pass_cost('m48-scene-clarity-plus5'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    out, ok = dict(pairs=[]), True
    for new, old in PAIRS:
        row = dict(run=new, reference=old, files={})
        for kind in KINDS:
            a, b = digest(RUNS / new / kind), digest(RUNS / old / kind)
            if a is None and b is None:
                continue
            row['files'][kind] = dict(identical=a == b and a is not None, sha256=a)
            ok &= a == b and a is not None
        row['m48'], row['m47'] = pass_cost(new), pass_cost(old)
        out['pairs'].append(row)
        cost = lambda c: f"{c['instructions'] / 1e6:,.0f} M / {c['ticks']:,} ticks" if c else 'no pass'
        print(new, {k: v['identical'] for k, v in row['files'].items()}, 'M47', cost(row['m47']), 'M48', cost(row['m48']))
    out['scene'] = scene()
    print('scene', out['scene'])
    out['all_identical'] = ok
    print('ALL IDENTICAL' if ok else 'DIFFERENCES FOUND')
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
