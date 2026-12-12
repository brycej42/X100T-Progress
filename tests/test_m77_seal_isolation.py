# SPDX-License-Identifier: GPL-2.0-or-later
"""M77: the snapshot writer's output isolation (src/x100t_dev/seal_snapshot.py; X100T_M77_REGRESSION_RECONCILIATION.md).
M70 and M76 each sealed their own empty output file; the M76 caller's guard checked only `.log` names. These tests use
disposable trees and show the refusal is structural: by file identity, location and stability, never by extension."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import seal_snapshot  # noqa: E402

NAMES = ('seal-write.log', 'seal.out', 'evidence.dat', 'notes', 'run.JSON')


def tree(tmp_path):
    root = tmp_path / 'root'
    (root / 'a').mkdir(parents=True)
    (root / 'a/one.txt').write_text('one')
    (root / 'two.bin').write_bytes(b'\x00\x01')
    return root


@pytest.mark.parametrize('name', NAMES)
def test_redirected_output_inside_the_tree_is_refused_whatever_its_name(tmp_path, name):
    root = tree(tmp_path)
    script = (f'import sys; sys.path.insert(0, {str(DEV / "src")!r}); from x100t_dev import seal_snapshot as s; '
              f'from pathlib import Path; r = Path({str(root)!r}); '
              f'print("starting", flush=True); '
              f's.write(r.parent / "seal", r, sorted(p for p in r.rglob("*") if p.is_file()))')
    log = root / name
    with open(log, 'w') as f:                       # the shell's redirection: created before the file list
        proc = subprocess.run([sys.executable, '-c', script], stdout=f, stderr=subprocess.STDOUT)
    assert proc.returncode != 0 and 'standard output or standard error' in log.read_text()
    assert not (root.parent / 'seal').exists() and not (root.parent / 'seal.partial').exists()


@pytest.mark.parametrize('name', NAMES)
def test_named_outputs_are_refused(tmp_path, name):
    root = tree(tmp_path)
    (root / name).write_text('verification results')
    with pytest.raises(ValueError, match='seal or verification output'):
        seal_snapshot.write(tmp_path / 'seal', root, sorted(p for p in root.rglob('*') if p.is_file()), outputs=[root / name])


def test_a_seal_cannot_include_itself_or_its_staging(tmp_path):
    root = tree(tmp_path)
    seal = root / 'records/new-end'
    inside = []
    for d in (seal, seal.with_name('new-end.partial')):
        d.mkdir(parents=True)
        (d / 'sources.sha256').write_text('a manifest')
        inside.append(d / 'sources.sha256')
    files = sorted(p for p in root.rglob('*') if p.is_file())
    assert [p for p, why in seal_snapshot.isolation_problems(seal, files) if why == 'inside the seal directory'] == inside
    with pytest.raises(ValueError, match='inside the seal directory'):
        seal_snapshot.write(root / 'records/other-end', root, files + [root / 'records/other-end/sources.sha256'])
    assert not (root / 'records/other-end').exists() and not (root / 'records/other-end.partial').exists()


def test_a_file_written_during_sealing_is_refused_and_the_seal_is_not_published(tmp_path, monkeypatch):
    root = tree(tmp_path)
    growing = root / 'growing.txt'
    growing.write_text('')
    real = seal_snapshot._digest
    calls = []

    def digest(data):
        if not calls:
            with open(growing, 'a') as f:            # another writer appends after the file list was taken
                f.write('late line\n')
        calls.append(1)
        return real(data)

    monkeypatch.setattr(seal_snapshot, '_digest', digest)
    files = sorted(p for p in root.rglob('*') if p.is_file())
    with pytest.raises(ValueError, match='changed'):
        seal_snapshot.write(tmp_path / 'seal', root, files)
    assert not (tmp_path / 'seal').exists() and (tmp_path / 'seal.partial').exists()


def test_a_clean_seal_still_verifies_and_keeps_the_manifest_form(tmp_path):
    root = tree(tmp_path)
    lines = seal_snapshot.write(tmp_path / 'seal', root, sorted(p for p in root.rglob('*') if p.is_file()))
    assert lines[0].endswith(' *./a/one.txt') and not (tmp_path / 'seal.partial').exists()
    assert seal_snapshot.verify(tmp_path / 'seal') == dict(entries=2, ok=2, bad=[], missing=[])


def test_the_m76_writer_records_its_failed_first_attempt():
    failed = DEV / 'records/m76-end-failed-1'
    assert (failed / 'FAILED.txt').exists()
    assert any('m76-end-write.out' in p for _, p in seal_snapshot.manifest(failed))
    assert not any('m76-end-write.out' in p for _, p in seal_snapshot.manifest(DEV / 'records/m76-end'))
