# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 regression inventory (X100T_M87_FINAL_REGRESSION.md): collected node IDs for M86 and M87 and their differences.

    python reports/m87_tools/regression_inventory.py collect LABEL    (pytest --collect-only of tests/ as it is now)
    python reports/m87_tools/regression_inventory.py derive           (the M86 list, from its sealed evidence)
    python reports/m87_tools/regression_inventory.py compare A B ...  (writes reports/m87-prov/inventory/compare-A-B-....json)"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)

OUT = PROV / 'inventory'
RECORDED = 3983


def collect_paths(paths, cwd, extra_path=(), guard=None):
    """Collect under `guard` (the milestone whose regression is reproduced: its tests import its own tool package,
    which installs that milestone's guard); default: the current one."""
    env = dict(os.environ)
    if guard is not None:
        env['X100T_WRITE_GUARD'] = str(guard)
    env['PYTHONPATH'] = os.pathsep.join([*map(str, extra_path), env.get('PYTHONPATH', '')])
    done = subprocess.run([sys.executable, '-B', '-m', 'pytest', '--collect-only', '-q', '-p', 'no:cacheprovider',
                           *map(str, paths)], cwd=cwd, env=env, capture_output=True, text=True)
    nodes = [l.strip() for l in done.stdout.splitlines() if '::' in l]
    if done.returncode != 0:
        raise SystemExit(done.stdout[-3000:] + done.stderr[-3000:])
    return nodes


def collect(label, guard=None):
    nodes = collect_paths(['tests'], DEV, guard=guard)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{label}-nodes.txt').write_bytes(('\n'.join(nodes) + '\n').encode())
    print(label, len(nodes))
    return nodes


def derive():
    """The M86 list, from M86's sealed evidence (its final regression's collected nodes)."""
    nodes = [n for n in (DEV / 'reports/m86-prov/inventory/m86-final-nodes.txt').read_text(encoding='utf-8').splitlines() if n]
    if len(nodes) != RECORDED or len(set(nodes)) != RECORDED:
        raise SystemExit(f'M86 recorded {RECORDED} tests, its list holds {len(nodes)}')
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'm86-nodes.txt').write_bytes(('\n'.join(nodes) + '\n').encode())
    print('m86', len(nodes))


def compare(*labels):
    sets = {l: [n for n in (OUT / f'{l}-nodes.txt').read_text(encoding='utf-8').splitlines() if n] for l in labels}
    out = dict(labels=list(labels), totals={l: len(v) for l, v in sets.items()}, steps=[])
    for a, b in zip(labels, labels[1:]):
        A, B = set(sets[a]), set(sets[b])
        files = sorted({n.split('::')[0] for n in A | B})
        per_file = {f: [sum(1 for n in A if n.startswith(f + '::')), sum(1 for n in B if n.startswith(f + '::'))]
                    for f in files}
        out['steps'].append(dict(frm=a, to=b, removed=sorted(A - B), added=sorted(B - A),
                                 files_changed_count={f: c for f, c in per_file.items() if c[0] != c[1]}))
    path = OUT / ('compare-' + '-'.join(labels) + '.json')
    path.write_bytes((json.dumps(out, indent=1) + '\n').encode())
    print(json.dumps(dict(totals=out['totals'], steps=[dict(frm=s['frm'], to=s['to'], removed=len(s['removed']),
                                                            added=len(s['added'])) for s in out['steps']])))


if __name__ == '__main__':
    stage = sys.argv[1]
    if stage == 'collect':
        collect(sys.argv[2], *map(int, sys.argv[3:4]))
    elif stage == 'derive':
        derive()
    elif stage == 'compare':
        compare(*sys.argv[2:])
