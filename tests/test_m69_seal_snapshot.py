# SPDX-License-Identifier: GPL-2.0-or-later
"""M69: snapshot seals are independent of the live tree (X100T_M69_HISTORICAL_INTEGRITY.md). Disposable fixtures only;
no established record is touched."""
import os
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import seal_snapshot as S  # noqa: E402


def tree(tmp_path):
    root = tmp_path / 'dev'
    (root / 'mod').mkdir(parents=True)
    (root / 'TEST_RESULTS.md').write_bytes(b'# results\r\nM68\r\n')
    (root / 'mod/fx.c').write_bytes(b'int x;\n')
    (root / 'copy.c').write_bytes(b'int x;\n')                 # same content as mod/fx.c: one object
    return root


def files(root):
    return [root / 'TEST_RESULTS.md', root / 'mod/fx.c', root / 'copy.c']


def test_a_live_change_leaves_the_snapshot_verifying(tmp_path):
    root = tree(tmp_path)
    seal = tmp_path / 'records/m00-end'
    S.write(seal, root, files(root))
    (root / 'TEST_RESULTS.md').write_bytes(b'# results\r\nM68\r\n## Milestone 69\r\n')
    (root / 'mod/fx.c').unlink()
    assert S.verify(seal) == dict(entries=3, ok=3, bad=[], missing=[])
    assert S.drift(seal, root) == dict(changed=['TEST_RESULTS.md'], missing=['mod/fx.c'])
    restored = S.restore(seal, 'TEST_RESULTS.md', tmp_path / 'out/TEST_RESULTS.md')
    assert Path(restored).read_bytes() == b'# results\r\nM68\r\n'


def test_manifest_keeps_the_established_form_and_paths_resolve_from_the_seal(tmp_path, monkeypatch):
    root = tree(tmp_path)
    seal = tmp_path / 'records/m00-end'
    lines = S.write(seal, root, files(root))
    assert all(len(l.split(' ', 1)[0]) == 64 and l.split(' ', 1)[1].startswith('*./') for l in lines)
    assert [p for _, p in S.manifest(seal)] == ['TEST_RESULTS.md', 'mod/fx.c', 'copy.c']
    monkeypatch.chdir(tmp_path / 'records')                    # the verifier does not depend on the working directory
    assert S.verify(seal.resolve())['ok'] == 3
    assert len(list((seal / 'objects').rglob('*'))) - len(list((seal / 'objects').iterdir())) == 2   # deduplicated


def test_objects_are_copies_not_links_and_read_only(tmp_path):
    root = tree(tmp_path)
    seal = tmp_path / 'records/m00-end'
    S.write(seal, root, files(root))
    for digest, path in S.manifest(seal):
        obj = S.object_path(seal, digest)
        assert os.stat(obj).st_nlink == 1 and not os.path.samefile(obj, root / path) and not obj.is_symlink()
        assert not os.access(obj, os.W_OK)


def test_a_corrupted_object_fails_verification_and_logs_are_outside_the_manifest(tmp_path):
    root = tree(tmp_path)
    seal = tmp_path / 'records/m00-end'
    S.write(seal, root, files(root))
    (seal / 'verify.log').write_text('anything')
    digest, _ = S.manifest(seal)[0]
    obj = S.object_path(seal, digest)
    os.chmod(obj, 0o666)
    obj.write_bytes(b'tampered')
    result = S.verify(seal)
    assert result['bad'] == ['TEST_RESULTS.md'] and result['ok'] == 2
    assert 'verify.log' not in (seal / 'sources.sha256').read_text()


def test_symbolic_links_and_existing_seals_are_refused(tmp_path, monkeypatch):
    root = tree(tmp_path)
    seal = tmp_path / 'records/m00-end'
    S.write(seal, root, files(root))
    with pytest.raises(FileExistsError):
        S.write(seal, root, files(root))
    monkeypatch.setattr(Path, 'is_symlink', lambda self: self.name == 'copy.c')
    with pytest.raises(ValueError, match='symbolic link'):
        S.write(tmp_path / 'records/m01-end', root, files(root))
