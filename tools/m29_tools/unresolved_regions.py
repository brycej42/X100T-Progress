# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 6: the 83 unresolved candidate-range values (M28 records, unchanged) sorted by the M29 regions.
A value inside EXCLUDED is a hazard-bank address, never a safe one; all 83 stay UNKNOWN. Writes
reports/m29-prov/unresolved_regions.json; refuses to overwrite. Offline. No camera."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from m29_tools.regions import classify

OUT = Path('reports/m29-prov/unresolved_regions.json')


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    t = json.loads(Path('reports/m28-prov/unresolved_values.json').read_text())
    f = json.loads(Path('reports/m28-prov/follow_readers.json').read_text())
    rows = [dict(addr=r['addr'], value=r['value'], region=classify(int(r['value'], 16), int(r['value'], 16) + 1),
                 reasons=r['reasons'], status='UNKNOWN') for r in t['rows']]
    out = dict(schema='m29-unresolved-regions-1', values=len(rows), by_region=dict(Counter(r['region'] for r in rows)),
               dereferenced=0, readers=f['readers'], reader_classes=f['classes'], rows=rows)
    OUT.write_text(json.dumps(out, indent=1))
    print(out['by_region'], out['readers'], out['reader_classes'])


if __name__ == '__main__':
    run()
