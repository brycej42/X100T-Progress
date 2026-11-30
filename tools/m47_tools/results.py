# SPDX-License-Identifier: GPL-2.0-or-later
"""M47 evidence summary (read only): identities against M45, C1-C7 recall, RESET, persistence, custom slot and
host-editor recipes, from the M47 runs in reports/custom-run. Writes reports/m47-prov/results.json. halation.json,
clarity.json, sizes.json and raw.json come from their own tools.

Usage: python reports/m47_tools/results.py"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
R = DEV / 'reports/custom-run'
SLOTS = {1: (3, [2, 1, 0, 0, 0, 0, 0]), 2: (20, [0, 0, 4, 1, 0, 0, 2]), 3: (15, [0, 0, 0, 0, 2, 2, 0]),
         4: (14, [1, 0, 2, 0, 1, 0, 1]), 5: (11, [0, 0, 0, 0, 0, 0, 0]), 6: (13, [0, 0, 3, 2, 0, 0, 2]), 7: (1, [1, 1, 1, 0, 0, 1, 1])}
FINAL = [1, 1, 4, 2, 0, 1, 1, 7]


def report(name):
    return json.loads((R / name / 'run.json').read_text())


def jpegs(name):
    return sorted((R / name).glob('*.JPG'))


def differing(a, b):
    x, y = (np.asarray(Image.open(p)).astype(np.int16) for p in (a, b))
    return int((x != y).any(axis=2).sum())


def summary(name):
    r = report(name)
    st = r['store']
    return dict(failure=r['failure'], live=st['values'], current_set=st['sets'][7]['values'], saves=st['saves'],
                load_status=st['load_status'], film=st['readback'].get('film'), clarity=st.get('clarity'),
                halo=r['state'].get('halo'), halo_color=r['state'].get('halo_color'), photos=len(r.get('photos', [])))


def main():
    out = {}
    out['identity'] = dict(
        chart_off_vs_m45=differing(jpegs('m47-chart-off')[-1], jpegs('m45-chart-off')[-1]),
        realistic_vs_m45_strong_warm=differing(jpegs('m47-halo-strong-warm-realistic')[-1], jpegs('m45-route-halo-strong-warm')[-1]),
        clarity0_vs_chart_off=differing(jpegs('m47-clarity-0')[-1], jpegs('m47-chart-off')[-1]))
    build = report('m47-recall-build')['store']['sets']
    out['recall'] = dict(saved={k: build[k - 1]['values'] for k in SLOTS},
                         recalled={k: summary(f'm47-recall-c{k}') for k in SLOTS},
                         expected={k: dict(film=f, values=v) for k, (f, v) in SLOTS.items()},
                         restart=summary('m47-recall-restart'))
    out['reset'] = summary('m47-reset-shooting2')
    out['reset']['sets'] = [s['values'] for s in report('m47-reset-shooting2')['store']['sets']]
    out['reset']['before_film'] = summary('m47-recall-restart')['film']
    final = {n: summary(n) for n in ('m47-final-ui', 'm47-final-persist-a', 'm47-final-persist-b', 'm47-final-slot',
                                     'm47-final-recipe-c1', 'm47-final-recipe-c2')}
    final['expected'] = FINAL
    a, b = jpegs('m47-final-persist-a'), jpegs('m47-final-persist-b')
    final['cold_boot_shot_vs_first'] = differing(b[-1], a[-1]) if a and b else None
    out['final'] = final
    out['ui'] = {n: summary(n) for n in ('m47-ui', 'm47-clarity-ui')}
    (DEV / 'reports/m47-prov/results.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:4000])


if __name__ == '__main__':
    main()
