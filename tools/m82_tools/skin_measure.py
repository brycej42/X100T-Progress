# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track C: read the m82-k-* runs (reports/m82_tools/skin_runs.py): failure, the live value 23, the current set's
stored value 23, the SMOOTH SKIN report (status, level, region, faces), the pass's instruction span, the JPEGs and their
mean luma difference from m82-k-chart-off.

    python reports/m82_tools/skin_measure.py OUT.json"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
SET7 = 32 + 52 * 7


def luma(path):
    return np.asarray(Image.open(io.BytesIO(path.read_bytes())).convert('L'), np.float64)


def row(run):
    d = json.loads((run / 'run.json').read_text())
    pk = d.get('peek') or {}
    live = bytes.fromhex(pk.get('0x5f2c00', ''))
    stored = bytes.fromhex(pk.get('0x5f0c00', ''))
    skin = [v for k, v in pk.items() if k not in ('0x5f2c00', '0x5f0c00')]
    jpgs = sorted(run.glob('*.JPG'))
    out = dict(run=run.name, failure=d.get('failure'), code_bytes=d.get('code_bytes'),
               live=list(struct.unpack('<32I', live)) if len(live) == 128 else None,
               stored23=stored[SET7 + 4 + 23] if len(stored) == 512 else None,
               stored_count=stored[24] if len(stored) == 512 else None,
               skin=list(struct.unpack('<4I', bytes.fromhex(skin[0]))) if skin else None,
               pass_instructions=[p['end_instructions'] - p['start_instructions'] for p in d.get('passes', []) if p.get('end_instructions')],
               jpegs=[dict(name=p.name, size=list(Image.open(p).size), bytes=p.stat().st_size) for p in jpgs])
    return out, (jpgs[0] if jpgs else None)


def main(out):
    rows, base = [], luma(RUNS / 'm82-k-chart-off/DSCF0001.JPG')
    for run in sorted(p for p in RUNS.glob('m82-k-*') if (p / 'run.json').exists()):
        r, jpg = row(run)
        if jpg is not None:
            y = luma(jpg)
            r['diff_from_chart_off'] = round(float(np.abs(y - base).mean()), 4) if y.shape == base.shape else 'size differs'
        rows.append(r)
        print(r['run'], r['failure'], 'live23', r['live'][23] if r['live'] else None, 'stored23', r['stored23'], 'skin', r['skin'],
              'pass', r['pass_instructions'], [(j['name'], j['size']) for j in r['jpegs']], r.get('diff_from_chart_off'))
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
