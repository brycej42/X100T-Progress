# SPDX-License-Identifier: GPL-2.0-or-later
"""M83: the write boundary for sealed evidence (src/x100t_dev/write_guard.py, X100T_M83_ARCHIVE_PROTECTION.md), on
disposable fixtures only: no real sealed file is touched. The audit hook is process-wide and permanent, so every hook
check runs in a child process."""
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
GUARD = DEV / 'src/x100t_dev/write_guard.py'


def load():
    import importlib.util
    spec = importlib.util.spec_from_file_location('guard_under_test', GUARD)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def tree(tmp_path):
    dev, exp = tmp_path / 'dev', tmp_path / 'm59-experimental'
    for rel in ('records/m82-end/sources.sha256', 'reports/m81-prov/pipeline/peek.json', 'reports/m82_tools/tool.py',
                'reports/m83-prov/a.json', 'reports/custom-run/m82-x/run.json', 'reports/custom-run/m83-x/run.json',
                'reports/launch-log/1.json', 'X100T_M82_HANDOFF.md', 'X100T_PROGRESS.md', 'mod/a.c'):
        (dev / rel).parent.mkdir(parents=True, exist_ok=True)
        (dev / rel).write_text('x')
    for rel in ('m82/draft/A.md', 'm60/qual80/m82-a/report.json', 'm60/qual80/m83-a/report.json', 'm83/x.txt'):
        (exp / rel).parent.mkdir(parents=True, exist_ok=True)
        (exp / rel).write_text('x')
    return dev, exp


@pytest.mark.parametrize('rel, protected', [
    ('records/m82-end/sources.sha256', True), ('records/m83-end/sources.sha256', False),
    ('records/m83-end.staging/x', False), ('records/m69-end/x', True),
    ('reports/m81-prov/pipeline/peek.json', True), ('reports/m82_tools/tool.py', True), ('reports/m64-prov/x', True),
    ('reports/m83-prov/a.json', False), ('reports/m83_tools/t.py', False),
    ('reports/custom-run/m82-x/run.json', True), ('reports/custom-run/m82-x.log', True),
    ('reports/custom-run/m83-x/run.json', False), ('reports/launch-log/2.json', False),
    ('X100T_M82_HANDOFF.md', True), ('X100T_M83_HANDOFF.md', False), ('X100T_PROGRESS.md', False), ('mod/a.c', False),
    ('reports/m83-prov/../m81-prov/pipeline/peek.json', True)])
def test_policy(tree, rel, protected):
    dev, exp = tree
    assert bool(load().protected_reason(dev / rel, 83, dev, exp)) is protected


@pytest.mark.parametrize('rel, protected', [('m82/draft/A.md', True), ('m60/qual80/m82-a/report.json', True),
                                            ('m60/qual80/m83-a/report.json', False), ('m60/pkg4/_native.pyd', True),
                                            ('m83/x.txt', False)])
def test_policy_experimental(tree, rel, protected):
    dev, exp = tree
    assert bool(load().protected_reason(exp / rel, 83, dev, exp)) is protected


def child(dev, exp, body):
    code = textwrap.dedent(f'''
        import importlib.util, json, os, shutil, subprocess, sys
        spec = importlib.util.spec_from_file_location('g', {str(GUARD)!r})
        g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
        g.install(83, dev={str(dev)!r}, experimental={str(exp)!r})
        dev, exp = {str(dev)!r}, {str(exp)!r}
        results = {{}}
        def attempt(name, fn):
            try:
                fn(); results[name] = 'allowed'
            except PermissionError:
                results[name] = 'refused'
        ''') + textwrap.dedent(body) + '\nprint(json.dumps(results))\n'
    out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env={**os.environ, 'X100T_WRITE_GUARD': ''})
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_hook_refuses_every_write_path(tree):
    dev, exp = tree
    r = child(dev, exp, '''
        sealed = os.path.join(dev, 'reports/m81-prov/pipeline/peek.json')
        attempt('open_w', lambda: open(sealed, 'w'))
        attempt('open_a', lambda: open(sealed, 'a'))
        attempt('open_rplus', lambda: open(sealed, 'r+'))
        attempt('os_open', lambda: os.open(sealed, os.O_WRONLY))
        attempt('read', lambda: open(sealed).read())
        attempt('utime', lambda: os.utime(sealed))
        attempt('chmod', lambda: os.chmod(sealed, 0o644))
        attempt('remove', lambda: os.remove(sealed))
        attempt('rename_from', lambda: os.rename(sealed, os.path.join(dev, 'reports/m83-prov/moved')))
        attempt('replace_onto', lambda: os.replace(os.path.join(dev, 'reports/m83-prov/a.json'), sealed))
        attempt('mkdir', lambda: os.mkdir(os.path.join(dev, 'reports/m81-prov/new')))
        attempt('rmtree', lambda: shutil.rmtree(os.path.join(dev, 'records/m82-end')))
        attempt('copy_into', lambda: shutil.copy(os.path.join(dev, 'mod/a.c'), os.path.join(dev, 'records/m82-end/a.c')))
        attempt('traversal', lambda: open(os.path.join(dev, 'reports/m83-prov/../m81-prov/x'), 'w'))
        attempt('child_output', lambda: subprocess.run([sys.executable, '-c', 'pass', '--output',
                                                        os.path.join(dev, 'reports/custom-run/m82-x')]))
        attempt('own_output', lambda: open(os.path.join(dev, 'reports/m83-prov/b.json'), 'w').close())
        attempt('own_run', lambda: open(os.path.join(dev, 'reports/custom-run/m83-y.log'), 'w').close())
        attempt('own_seal', lambda: os.makedirs(os.path.join(dev, 'records/m83-end')))
        ''')
    allowed = {'read', 'own_output', 'own_run', 'own_seal'}
    assert {k for k, v in r.items() if v == 'allowed'} == allowed, r
    assert (dev / 'reports/m81-prov/pipeline/peek.json').read_text() == 'x'


def test_hook_resolves_junctions_and_symlinks(tree):
    dev, exp = tree
    link = dev / 'reports/m83-prov/alias'
    if os.name == 'nt':
        import _winapi
        _winapi.CreateJunction(str(dev / 'reports/m81-prov'), str(link))
    else:
        os.symlink(dev / 'reports/m81-prov', link)
    r = child(dev, exp, f'''
        attempt('through_link', lambda: open(os.path.join({str(link)!r}, 'pipeline/peek.json'), 'w'))
        attempt('new_link_to_sealed_name', lambda: os.symlink(os.path.join(dev, 'mod/a.c'),
                                                             os.path.join(dev, 'records/m82-end/link')))
        ''')
    assert r['through_link'] == 'refused'
    assert r['new_link_to_sealed_name'] == 'refused'


def test_reused_historical_helper_cannot_write_its_old_destination(tree):
    """M82's incident, reproduced on a fixture: a helper that writes a fixed path in an earlier milestone's
    provenance (as M81's pipeline_runs.peek did) fails under the guard instead of rewriting the file."""
    dev, exp = tree
    r = child(dev, exp, '''
        from pathlib import Path
        def peek():                                   # an earlier milestone's helper with a fixed destination
            f = Path(dev) / 'reports/m81-prov/pipeline/peek.json'
            f.write_text('x')
            return f
        attempt('historical_peek', peek)
        ''')
    assert r == {'historical_peek': 'refused'}


def test_output_dir_contains_and_creates(tree, monkeypatch):
    g = load()
    dev, exp = tree
    monkeypatch.setattr(g, 'DEV', dev)
    out = g.output_dir(83, 'thumb')
    assert out.is_dir() and out.parent.name == 'm83-prov'
    with pytest.raises(PermissionError):
        g.output_dir(83, '..', 'm81-prov')


def test_snapshot_tells_content_from_metadata(tmp_path):
    g = load()
    a, b = tmp_path / 'a', tmp_path / 'b'
    a.write_text('one')
    b.write_text('two')
    before = g.snapshot([a, b])
    os.utime(a, ns=(before[a.as_posix()][1] + 10**9, before[a.as_posix()][1] + 10**9))
    b.write_text('TWO')
    after = g.snapshot([a, b])
    assert g.compare(before, after) == dict(content=[b.as_posix()], metadata=[a.as_posix()], added=[], missing=[])


def test_shim_installs_the_guard_in_children():
    shim = (DEV / 'shims/sitecustomize.py').read_text()
    assert "os.environ.get('X100T_WRITE_GUARD')" in shim and "module.install(int(current))" in shim
    assert 'spec_from_file_location' in shim       # by path: the package __init__ would load the emulator
