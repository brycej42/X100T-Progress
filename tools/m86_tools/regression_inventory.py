# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 regression inventory (X100T_M86_TEST_INVENTORY.md): collected node IDs for M84, M85 and M86, and their
differences, machine-readable.

    python reports/m86_tools/regression_inventory.py collect LABEL [GUARD] (pytest --collect-only of tests/ as it is now;
                                                                      writes reports/m86-prov/inventory/LABEL-nodes.txt)
    python reports/m86_tools/regression_inventory.py derive           (M84 and M85 node lists from the sealed evidence)
    python reports/m86_tools/regression_inventory.py compare A B ...  (writes inventory/compare-A-B-....json)

derive: the M84 and M85 final regressions froze every input (reports/m8N-prov/final/freeze-before.json). Test files
whose hash equals in both freezes have the same nodes. A file changed between them is restored from the seal that
holds that version (records/m84-end, records/m85-end) into a scratch directory outside the workspace and collected
there alone; a file absent from a freeze has no nodes in that milestone. The M85 list is the current collection when
every test file still has its M85 frozen hash (checked). The totals must equal the recorded results (3,699, 3,752)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV, SCRATCH  # noqa: E402  (installs the write guard)
from x100t_dev import seal_snapshot, write_guard  # noqa: E402

OUT = PROV / 'inventory'
RECORDED = {'m84': 3699, 'm85': 3752}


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


def frozen_tests(milestone):
    freeze = json.loads((DEV / f'reports/m{milestone}-prov/final/freeze-before.json').read_text())
    return {k: v for k, v in freeze.items() if k.startswith('tests/') and k.endswith('.py')}


def test_shapes(source):
    """Each test function's name and decorator source: what decides its collected node IDs."""
    import ast
    tree = ast.parse(source)
    return {n.name: [ast.unparse(d) for d in n.decorator_list] for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test')}


def restore_collect(seal, files, guard, later_nodes, later_seal):
    """Nodes of `files` (relative tests/ paths) as sealed in `seal`. Each file is restored alone into a scratch tests
    directory and collected there. A file that cannot be collected outside the workspace (module-level reads relative
    to it) is resolved by syntax: when its test names and decorators equal the later sealed version's, its nodes are
    the later collection's; otherwise the derivation refuses. Returns nodes and how each file was resolved."""
    nodes, how = [], {}
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=SCRATCH) as tmp:
        tests = Path(tmp) / 'tests'
        tests.mkdir()
        for rel in files:
            target = tests / Path(rel).name
            seal_snapshot.restore(seal, rel, target)
            try:
                found = collect_paths([target], tmp, (DEV / 'tests', DEV / 'src'), guard)
                nodes += ['tests/' + n.split('tests/', 1)[1] for n in found]
                how[rel] = 'collected from the seal'
            except SystemExit:
                with tempfile.TemporaryDirectory(dir=SCRATCH) as tmp2:
                    later = Path(tmp2) / 'later.py'
                    seal_snapshot.restore(later_seal, rel, later)
                    if test_shapes(target.read_text(encoding='utf-8')) != test_shapes(later.read_text(encoding='utf-8')):
                        raise SystemExit(f'{rel}: not collectable outside the workspace and its tests changed')
                nodes += [n for n in later_nodes if n.split('::')[0] == rel]
                how[rel] = 'same test names and decorators as the later seal; later nodes'
    return nodes, how


def derive():
    f84, f85 = frozen_tests(84), frozen_tests(85)
    now = {p.relative_to(DEV).as_posix(): write_guard.sha256(p) for p in (DEV / 'tests').glob('**/*.py')
           if '__pycache__' not in p.parts}
    stale = sorted(k for k in f85 if now.get(k) != f85[k]) + sorted(set(now) - set(f85))
    if stale:
        raise SystemExit(f'tests changed since the M85 regression, collect M85 from the seal instead: {stale[:10]}')
    m85 = collect('m85', guard=85)
    changed = sorted(k for k in f84 if k in f85 and f84[k] != f85[k])
    manifest = {p.lstrip('*./'): d for d, p in seal_snapshot.manifest(DEV / 'records/m84-end')}
    for rel in changed:
        if manifest.get(rel) != f84[rel]:
            raise SystemExit(f'{rel}: records/m84-end does not hold the M84 frozen version')
    keep = [n for n in m85 if n.split('::')[0] in f84 and n.split('::')[0] not in changed]
    restored, how = restore_collect(DEV / 'records/m84-end', changed, 84, m85, DEV / 'records/m85-end')
    m84 = sorted(keep + restored)
    (OUT / 'm84-nodes.txt').write_bytes(('\n'.join(m84) + '\n').encode())
    for label, nodes in (('m84', m84), ('m85', m85)):
        assert len(nodes) == len(set(nodes)), label
        print(label, len(nodes), 'recorded', RECORDED[label], 'OK' if len(nodes) == RECORDED[label] else 'MISMATCH')
    (OUT / 'derivation.json').write_bytes((json.dumps(dict(
        changed_between_m84_and_m85=changed, resolved=how, added_in_m85=sorted(set(f85) - set(f84)),
        removed_in_m85=sorted(set(f84) - set(f85)), m84=len(m84), m85=len(m85), recorded=RECORDED), indent=1) + '\n').encode())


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
