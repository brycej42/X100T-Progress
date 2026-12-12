# SPDX-License-Identifier: GPL-2.0-or-later
"""M70: find the representation a stock setting is converted to (X100T_M70_EXTENDED_TONE.md, X100T_M70_NOISE_REDUCTION.md).

    python reports/m70_tools/trace.py RUN_DIR [RUN_DIR ...] OUT.json

Reads the five full-DRAM dumps of an m70-x-* run (runs.py group `trace`): d0, d1 (idle pair), d2 (after opening and
closing the row with no change), d3 (after +2), d4 (after returning to the original value). A 32-bit word is a
candidate when it is equal in d0, d1 and d2 (not moved by time or by the menu itself), differs in d3, and is back in d4.
Candidates are grouped into runs of nearby words (gap <= 64 bytes); each group is reported with its address range, word
count and the d2/d3 words of its first 16 entries. Read only."""
import json
import sys
from pathlib import Path

import numpy as np


def load(run, i):
    return np.memmap(Path(run) / f'dump{i:02d}.bin', dtype='<u4', mode='r')


def analyse(run):
    d = [load(run, i) for i in range(5)]
    cand = (d[0] == d[1]) & (d[1] == d[2]) & (d[3] != d[2]) & (d[4] == d[2])
    idle_noise = int((d[0] != d[1]).sum())
    menu_noise = int((d[1] != d[2]).sum())
    changed = int((d[3] != d[2]).sum())
    idx = np.nonzero(cand)[0]
    groups = []
    start = prev = None
    for i in idx:
        if start is None:
            start = prev = i
        elif (i - prev) * 4 > 64:
            groups.append((start, prev))
            start = prev = i
        else:
            prev = i
    if start is not None:
        groups.append((start, prev))
    out = []
    for a, b in groups:
        sel = [i for i in idx if a <= i <= b][:16]
        out.append(dict(lo=hex(a * 4), hi=hex(b * 4 + 4), words=int(((idx >= a) & (idx <= b)).sum()),
                        before=[f'{int(d[2][i]):08x}' for i in sel], after=[f'{int(d[3][i]):08x}' for i in sel],
                        addresses=[hex(int(i) * 4) for i in sel]))
    return dict(run=str(run), idle_noise_words=idle_noise, menu_noise_words=menu_noise, changed_words=changed,
                candidates=int(cand.sum()), groups=out)


if __name__ == '__main__':
    res = [analyse(r) for r in sys.argv[1:-1]]
    Path(sys.argv[-1]).write_text(json.dumps(res, indent=1))
    for r in res:
        print(r['run'], 'idle', r['idle_noise_words'], 'menu', r['menu_noise_words'], 'changed', r['changed_words'],
              'candidates', r['candidates'], 'groups', len(r['groups']))
        for g in r['groups'][:40]:
            print('  ', g['lo'], g['hi'], g['words'], list(zip(g['addresses'], g['before'], g['after']))[:4])
