# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 1 (X100T_M85_BASELINE.md): why records/m84-end holds 106 fewer entries than records/m83-end, from the two
manifests only (no live files). Every path is classified as common (same bytes / changed bytes), only in m83-end or
only in m84-end, and each group is broken down by area. Each seal holds its own milestone's provenance
(reports/mNN-prov) and run files (reports/custom-run/mNN-*), so those areas are expected to differ.

    python reports/m85_tools/seal_inventory.py      (writes reports/m85-prov/baseline/seal-inventory.json)"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402  (installs the write guard)


def manifest(name):
    out = {}
    for line in (DEV / 'records' / name / 'sources.sha256').read_text().splitlines():
        digest, path = line.split(' *./', 1)
        out[path.strip('\r')] = digest
    return out


def area(path):
    parts = path.split('/')
    if parts[0] == 'reports' and len(parts) > 2 and parts[1].endswith('-prov'):
        return '/'.join(parts[:3]) if len(parts) > 3 else '/'.join(parts[:2]) + '/(top)'
    if parts[0] == 'reports' and parts[1] == 'custom-run':
        return 'reports/custom-run/' + parts[2].split('-')[0] + '-* (run logs and exit codes)'
    if parts[0] == 'reports' and len(parts) == 3 and parts[1].endswith('_tools'):
        return 'reports/' + parts[1]
    if len(parts) == 1:
        return 'top-level reports and standing documents'
    return '/'.join(parts[:2]) if parts[0] in ('reports', 'tests', 'mod', 'src', 'adapted') else parts[0]


def main():
    a, b = manifest('m83-end'), manifest('m84-end')
    common = a.keys() & b.keys()
    changed = sorted(p for p in common if a[p] != b[p])
    only_a, only_b = sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys())
    expected_a = [p for p in only_a if p.startswith(('reports/m83-prov/', 'reports/custom-run/m83-'))]
    out = dict(m83_entries=len(a), m84_entries=len(b), difference=len(b) - len(a), common=len(common),
               common_same=len(common) - len(changed), common_changed=changed,
               only_m83=len(only_a), only_m83_by_area=Counter(map(area, only_a)).most_common(),
               only_m83_outside_m83_evidence=[p for p in only_a if p not in expected_a],
               only_m84=len(only_b), only_m84_by_area=Counter(map(area, only_b)).most_common())
    target = PROV / 'baseline' / 'seal-inventory.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    print(f"m83 {len(a)}  m84 {len(b)}  common {len(common)} (changed {len(changed)})  only m83 {len(only_a)}  "
          f"only m84 {len(only_b)}  only-m83 outside M83's own evidence: {len(out['only_m83_outside_m83_evidence'])}")


if __name__ == '__main__':
    main()
