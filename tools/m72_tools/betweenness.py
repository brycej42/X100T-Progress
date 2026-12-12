# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: half-step betweenness on the m70-tone step wedge (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md). Read only.

    python reports/m72_tools/betweenness.py [--plan-d] RUNS.json [RUNS.json ...]

With --plan-d the half levels are read from the plan-d reruns (m72-p4-h-hl*, m72-p4-sh*); the integer levels stay the
plan-b runs, which plan-d reproduces byte for byte (m72-p4-h-hl+1).

For the HL series at 1/250 s (m72-h-*) and the SH series at 1/125 s (m72-sh*), each wedge step's mean of the three
channel means, per level -2 ... +2; every half value must lie between its two integer neighbors (inclusive)."""
import json
import sys

LEVELS = ['-2', '-1.5', '-1', '-0.5', '0', '+0.5', '+1', '+1.5', '+2']


def main(paths, plan_d=False):
    runs = {}
    for p in paths:
        runs.update({r['run']: r for r in json.load(open(p))})
    for prefix, label in (('m72-h-hl', 'HL 1/250 s'), ('m72-sh', 'SH 1/125 s')):
        def source(v):
            if plan_d and v not in ('-2', '-1', '0', '+1', '+2'):
                return prefix.replace('m72-', 'm72-p4-') + v
            return prefix + v
        rows = [[round(sum(s['mean']) / 3, 2) for s in runs[source(v)]['measure']['steps']] for v in LEVELS]
        bad = checked = moving = 0
        print(label)
        for s in range(len(rows[0])):
            col = [r[s] for r in rows]
            for i in (1, 3, 5, 7):
                lo, hi = sorted((col[i - 1], col[i + 1]))
                checked += 1
                bad += not (lo <= col[i] <= hi)
                moving += col[i - 1] != col[i + 1]
            if len(set(col)) > 1:
                print('  step %2d input %6.2f' % (s, runs[prefix + '0']['measure']['steps'][s]['input']), col)
        print('  half values checked %d, with differing neighbors %d, outside their neighbors %d' % (checked, moving, bad))


if __name__ == '__main__':
    args = sys.argv[1:]
    main([a for a in args if a != '--plan-d'], '--plan-d' in args)
