# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 host tier: the emulator identity guard and the canonical launcher. Negative cases use test doubles (temporary
files and fake `fujimod` packages); the workspace build is only hashed, never loaded. No camera."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
WORKSPACE = DEV.parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import emulator_identity as I  # noqa: E402

WORKSPACE_NATIVE = WORKSPACE / 'fujimod/bindings/python/python/fujimod/_native.pyd'
FULL_FORK = 'bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8'
FULL_WORKSPACE = 'e9d6c57f1e92b5eece7c1f5ae39ea0e2d89f0625ef73d4f97d6ebf7261d4b099'


def python(code, env=None, cwd=None):
    return subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env=env, cwd=cwd, timeout=300)


def base_env(**extra):
    env = dict(os.environ)
    env.update(extra)
    return env


# ---------------- the recorded hashes are complete ----------------
def test_full_hashes_are_recorded_not_prefixes():
    assert I.APPROVED_SHA256 == FULL_FORK and len(I.APPROVED_SHA256) == 64
    assert FULL_WORKSPACE in I.REJECTED and all(len(h) == 64 for h in I.REJECTED)


# ---------------- this process (pytest) runs the approved fork ----------------
def test_this_process_runs_the_approved_fork():
    import fujimod._native as native
    record = I.identity()
    assert record['sha256'] == FULL_FORK and Path(record['path']) == I.APPROVED_NATIVE.resolve()
    assert Path(native.__file__).resolve() == I.APPROVED_NATIVE.resolve()


# ---------------- negative cases (test doubles; nothing wrong is loaded) ----------------
def test_rejects_the_workspace_emulator_by_hash():
    with pytest.raises(I.EmulatorIdentityError, match='workspace FujiMod build'):
        I.check_file(WORKSPACE_NATIVE)


def test_rejects_an_invalid_path(tmp_path):
    with pytest.raises(I.EmulatorIdentityError, match='missing or not a file'):
        I.check_file(tmp_path)                           # a directory


def test_rejects_a_missing_executable(tmp_path):
    with pytest.raises(I.EmulatorIdentityError, match='missing'):
        I.check_file(tmp_path / '_native.pyd')
    with pytest.raises(I.EmulatorIdentityError):
        I.check_file(None)


def test_rejects_an_unexpected_hash(tmp_path):
    fake = tmp_path / '_native.pyd'
    fake.write_bytes(b'not the emulator')
    with pytest.raises(I.EmulatorIdentityError, match='is not the approved fork'):
        I.check_file(fake)


def test_rejects_a_valid_looking_file_with_wrong_bytes(tmp_path):
    fake = tmp_path / 'fujimod' / '_native.pyd'
    fake.parent.mkdir()
    data = bytearray(I.APPROVED_NATIVE.read_bytes())
    data[len(data) // 2] ^= 0xFF                                       # same name and size, one byte changed
    fake.write_bytes(bytes(data))
    with pytest.raises(I.EmulatorIdentityError, match='is not the approved fork'):
        I.check_file(fake)


def test_rejects_the_approved_bytes_at_another_path(tmp_path):
    import hashlib
    payload = b'stand-in bytes'
    approved = tmp_path / 'approved' / '_native.pyd'
    approved.parent.mkdir()
    approved.write_bytes(payload)
    copy = tmp_path / 'elsewhere' / '_native.pyd'
    copy.parent.mkdir()
    copy.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    assert I.check_file(approved, approved=approved, approved_sha256=digest)['sha256'] == digest
    with pytest.raises(I.EmulatorIdentityError, match='must be loaded from'):
        I.check_file(copy, approved=approved, approved_sha256=digest)


def fake_fujimod(root):
    package = root / 'fujimod'
    package.mkdir(parents=True)
    (package / '__init__.py').write_text('FAKE = True\n')
    (package / '_native.py').write_text('raise SystemExit("the fake emulator was executed")\n')
    return root


def test_without_fork_env_a_fresh_process_still_selects_the_fork(tmp_path):
    """The workspace bindings first on PYTHONPATH, as env.sh alone leaves it, and a fake package before them."""
    fake = fake_fujimod(tmp_path / 'fake')
    paths = [str(fake), str(WORKSPACE / 'fujimod/bindings/python/python'), str(DEV / 'src')] + os.environ.get('PYTHONPATH', '').split(os.pathsep)
    out = python('import x100t_dev, json; from x100t_dev import emulator_identity as I; print(json.dumps(I.identity()))',
                 env=base_env(PYTHONPATH=os.pathsep.join(paths)), cwd=tmp_path)
    assert out.returncode == 0, out.stderr[-2000:]
    record = json.loads(out.stdout.strip().splitlines()[-1])
    assert record['sha256'] == FULL_FORK and Path(record['path']) == I.APPROVED_NATIVE.resolve()


def test_direct_fujimod_import_is_intercepted_by_the_shim(tmp_path):
    """No x100t_dev import at all: the shims' import hook still loads the verified fork, not the fake first on the path."""
    fake = fake_fujimod(tmp_path / 'fake')
    out = python('import fujimod._native as n, fujimod; print(n.__file__); print(hasattr(fujimod, "FAKE"))',
                 env=base_env(PYTHONPATH=os.pathsep.join([str(fake), str(WORKSPACE / 'fujimod/bindings/python/python'),
                                                          str(DEV / 'src'), str(DEV / 'shims')])), cwd=tmp_path)
    assert out.returncode == 0, out.stderr[-2000:]
    lines = out.stdout.strip().splitlines()
    assert Path(lines[-2]).resolve() == I.APPROVED_NATIVE.resolve() and lines[-1] == 'False'


def test_refuses_when_another_fujimod_was_imported_first(tmp_path):
    """Without the shims (no import hook), a process that imports another fujimod first is refused by x100t_dev."""
    fake = fake_fujimod(tmp_path / 'fake')
    out = python('import fujimod; import x100t_dev',
                 env=base_env(PYTHONPATH=os.pathsep.join([str(fake), str(DEV / 'src')])), cwd=tmp_path)
    assert out.returncode != 0 and 'EmulatorIdentityError' in out.stderr and 'already imported' in out.stderr
    assert 'the fake emulator was executed' not in out.stderr


def test_conflicting_package_earlier_on_the_path_is_not_chosen(tmp_path):
    fake = fake_fujimod(tmp_path / 'fake')
    out = python('import x100t_dev, fujimod, sys; print(fujimod.__file__); print(hasattr(fujimod, "FAKE"))',
                 env=base_env(PYTHONPATH=os.pathsep.join([str(fake), str(DEV / 'src'), str(DEV / 'shims')])), cwd=tmp_path)
    assert out.returncode == 0, out.stderr[-2000:]
    lines = out.stdout.strip().splitlines()
    assert Path(lines[-2]).resolve().parent == (I.FORK_BINDINGS / 'fujimod').resolve() and lines[-1] == 'False'


# ---------------- the launcher ----------------
def test_launcher_records_identity_and_preserves_exit_status(tmp_path):
    out = subprocess.run([sys.executable, '-m', 'x100t_dev.launch', '--log', str(tmp_path), '--', '-c',
                          'import x100t_dev, sys; from x100t_dev import emulator_identity as I; print(I.identity()["sha256"]); sys.exit(7)'],
                         capture_output=True, text=True, cwd=DEV, timeout=300)
    assert out.returncode == 7 and FULL_FORK in out.stdout
    records = [json.loads(p.read_text()) for p in tmp_path.glob('*.json')]
    assert len(records) == 1 and records[0]['exit_code'] == 7 and records[0]['emulator']['sha256'] == FULL_FORK
    assert records[0]['arguments'][0] == '-c' and records[0]['status'] == 'finished'


def test_launcher_preserves_a_native_crash_status(tmp_path):
    code = 'import os; os._exit(-1073741819 if os.name == "nt" else 139)'     # 0xC0000005 as a signed 32-bit value
    out = subprocess.run([sys.executable, '-m', 'x100t_dev.launch', '--log', str(tmp_path), '--', '-c', code],
                         capture_output=True, text=True, cwd=DEV, timeout=300)
    record = json.loads(next(tmp_path.glob('*.json')).read_text())
    assert out.returncode == record['exit_code'] and record['exit_hex'] in ('0xc0000005', '0x0000008b')


def test_shell_launcher_works_from_a_fresh_shell_without_setup(tmp_path):
    """A clean environment: no PYTHONPATH, no env.sh, no fork_env.sh; the script sources them itself."""
    bash = Path(r'C:\Program Files\Git\bin\bash.exe')
    if not bash.exists():
        pytest.fail('Git Bash is required for the shell launcher test')
    env = {k: v for k, v in os.environ.items() if k in ('SYSTEMROOT', 'WINDIR', 'PATH', 'USERPROFILE', 'HOMEDRIVE', 'HOMEPATH', 'COMSPEC')}
    script = (DEV / 'x100t-run.sh').as_posix()
    out = subprocess.run([str(bash), '-lc', '"%s" --log "%s" -- -c "import x100t_dev; from x100t_dev import emulator_identity as I; print(I.identity()[\'sha256\'])"'
                          % (script, tmp_path.as_posix())], capture_output=True, text=True, env=env, timeout=600)
    assert out.returncode == 0, (out.stdout + out.stderr)[-2000:]
    assert FULL_FORK in out.stdout and len(list(tmp_path.glob('*.json'))) == 1


def test_test_harness_selected_the_fork_before_collection():
    import conftest
    assert conftest.EMULATOR['sha256'] == FULL_FORK


# ---------------- harness guard: no user-owned code starts an emulator run around the launcher ----------------
def test_no_emulator_run_bypasses_the_launcher():
    import re
    offenders = []
    sources = list((DEV / 'src/x100t_dev').glob('*.py')) + list((DEV / 'tests').glob('*.py')) + list((DEV / 'reports/m40_tools').glob('*.py'))
    for path in sources:
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if re.search(r"""['"]x100t_dev\.still_effects['"]""", line) and 'sys.executable' in line and 'x100t_dev.launch' not in line:
                offenders.append('%s:%d' % (path.relative_to(DEV).as_posix(), number))
    assert offenders == []


def test_guard_is_installed_in_the_package_and_the_shims():
    assert '_emulator_identity.select()' in (DEV / 'src/x100t_dev/__init__.py').read_text()
    assert '_guard_fujimod_imports()' in (DEV / 'shims/sitecustomize.py').read_text()
    assert "report['emulator'] = emulator_identity.identity()" in (DEV / 'src/x100t_dev/still_effects.py').read_text()
