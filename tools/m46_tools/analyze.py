# SPDX-License-Identifier: GPL-2.0-or-later
"""M46 evidence summary: read-only analysis of the final menu-architecture runs. Writes reports/m46-prov/results.json.

Runs (reports/m46-prov/final-ui): tabs, play, persist-a, persist-b, cancel. Alignment: reports/m46-prov/diag/m46-arch12.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_extent import runs  # noqa: E402

FINAL = DEV / 'reports/m46-prov/final-ui'
ALIGN = DEV / 'reports/m46-prov/diag/m46-arch12'
M44_PERSIST = DEV / 'reports/nested-final/persist-a'
OUT = DEV / 'reports/m46-prov/results.json'
# (panel, row center y, label) for every value the alignment run shows on a page.
VALUES = [('09', 264, 'OFF'), ('09', 312, 'WEAK'), ('11', 264, 'SMALL'), ('16', 216, 'STRONG'), ('22', 264, 'LARGE'),
          ('33', 216, 'MEDIUM'), ('27', 264, 'WARM'), ('39', 264, 'NEUTRAL')]
STOCK_EDGE_PANEL = DEV / 'reports/m46-prov/diag/m46-down-stock/drive-09-panel.png'


def pixels(path):
    return np.asarray(Image.open(path)).astype(np.int16)


def differing(a, b):
    return int((pixels(a) != pixels(b)).any(axis=2).sum())


def run(name):
    return json.loads((FINAL / name / 'run.json').read_text())


def main():
    results = {}
    for name in ('tabs', 'play', 'persist-a', 'persist-b', 'cancel'):
        report = run(name)
        store = report.get('store', {})
        results[name] = dict(failure=report['failure'], values=store.get('values'), saves=store.get('saves'),
                             load_status=store.get('load_status'), save_status=store.get('save_status'),
                             halt=report.get('halt', {}).get('kind'), photos=len(report.get('photos', [])))
    first, second = FINAL / 'persist-a/DSCF0001.JPG', FINAL / 'persist-b/DSCF0002.JPG'   # persist-b's card keeps the first shot as 0001
    results['pixels'] = dict(persist_a_vs_m44_persist_a=differing(first, M44_PERSIST / 'DSCF0001.JPG'),
                             persist_b_vs_persist_a=differing(second, first),
                             persist_a_bytes=first.stat().st_size, m44_bytes=(M44_PERSIST / 'DSCF0001.JPG').stat().st_size)
    stock = [r for r in runs(STOCK_EDGE_PANEL, 200, 232, 500, 655) if r['left'] > 480]
    edges = {}
    for panel, y, label in VALUES:
        found = [r for r in runs(ALIGN / f'drive-{panel}-panel.png', y - 12, y + 12, 90, 659,
                                 minimum=25 if label == 'NEUTRAL' else 60) if r['left'] > 440]
        edges[label] = found[-1]['right'] if found else None
    results['alignment'] = dict(stock_edge=stock[-1]['right'], value_edges=edges)
    OUT.write_text(json.dumps(results, indent=1))
    print(json.dumps(results, indent=1))


if __name__ == '__main__':
    main()
