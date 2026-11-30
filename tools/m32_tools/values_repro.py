# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 Gate 5: reproduce the M30 46-value exploration unchanged (reports/m30_tools/values_46.py, same limits) into
reports/m32-prov/values_46_repro.json and compare every row with the M30 record. Offline. No camera."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'm17_tools')]
from m30_tools import values_46 as V

OUT = Path('reports/m32-prov/values_46_repro.json')


def main():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    V.OUT = OUT
    V.run()
    a = json.loads(Path('reports/m30-prov/values_46.json').read_text())['rows']
    b = json.loads(OUT.read_text())['rows']
    diff = [(x['addr'], x['status'], y['status']) for x, y in zip(a, b) if x != y]
    print('rows', len(a), len(b), 'differences', len(diff), diff[:5])


if __name__ == '__main__':
    main()
