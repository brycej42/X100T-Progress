# SPDX-License-Identifier: GPL-2.0-or-later
"""Which FujiMod emulator this process runs (M40). The emulator is the native extension `fujimod/_native.pyd`, loaded
from whichever `fujimod` package comes first on sys.path. The project's runs need the local fork: only it models the
X100T bus1 USB charge controller at address 0x0A, which stock firmware writes at every auto power-off
(X100T_M39_POWER_OFF.md). The workspace build refuses that write.

`select()` runs when the x100t_dev package is imported, so every user-owned emulator entry point (tests, run harness,
probes, tools) goes through it without any remembered environment setup:

1. If `fujimod` is not imported yet, the fork's bindings directory is put first on sys.path, whatever PYTHONPATH says.
2. The extension file that import would load is resolved to its canonical path and its complete SHA-256 is compared
   with APPROVED_SHA256 before it is loaded. The workspace build, a missing or unreadable file, a file at any other
   path, and any other bytes are refused. No other module is ever chosen instead.
3. The extension is imported and its `__file__` must be that same file.
4. If `fujimod` was already imported from anywhere else, the process is refused.

Refusal raises EmulatorIdentityError, so a process that cannot run the approved emulator fails closed. `identity()`
returns the verified record (path, size, hash) for run records and reports. Host only; no camera."""
import hashlib
import importlib.util
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
FORK_BINDINGS = DEV / 'fork/fujimod/bindings/python/python'
APPROVED_NATIVE = FORK_BINDINGS / 'fujimod' / '_native.pyd'
APPROVED_SHA256 = 'bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8'
# Known builds that must never run here, by complete hash.
REJECTED = {
    'e9d6c57f1e92b5eece7c1f5ae39ea0e2d89f0625ef73d4f97d6ebf7261d4b099':
        'workspace FujiMod build (fujimod/bindings/python): no bus1 device 0x0A, refuses every X100T auto power-off',
}

_identity = None


class EmulatorIdentityError(RuntimeError):
    pass


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()


def check_file(path, approved=APPROVED_NATIVE, approved_sha256=APPROVED_SHA256):
    """The identity record of `path` if it is the approved emulator; EmulatorIdentityError otherwise. Reads bytes only;
    never loads or executes the file."""
    if path is None:
        raise EmulatorIdentityError('no FujiMod native extension was found')
    candidate = Path(path)
    if not candidate.is_file():
        raise EmulatorIdentityError('FujiMod native extension missing or not a file: %s' % candidate)
    canonical = candidate.resolve(strict=True)
    digest = sha256(canonical)
    if digest in REJECTED:
        raise EmulatorIdentityError('refusing %s: %s (sha256 %s)' % (canonical, REJECTED[digest], digest))
    if digest != approved_sha256:
        raise EmulatorIdentityError('refusing %s: sha256 %s is not the approved fork %s' % (canonical, digest, approved_sha256))
    if canonical != Path(approved).resolve(strict=True):
        raise EmulatorIdentityError('refusing %s: the approved bytes must be loaded from %s' % (canonical, Path(approved).resolve()))
    return dict(path=str(canonical), size=canonical.stat().st_size, sha256=digest)


def _native_file_of(package_dir):
    candidates = sorted(Path(package_dir).glob('_native*.pyd')) + sorted(Path(package_dir).glob('_native*.so'))
    if len(candidates) != 1:
        raise EmulatorIdentityError('expected one native extension in %s, found %s' % (package_dir, [c.name for c in candidates]))
    return candidates[0]


def select():
    """Select and verify the approved emulator for this process (idempotent)."""
    global _identity
    if _identity is not None:
        return _identity
    if 'fujimod' in sys.modules:
        package = getattr(sys.modules['fujimod'], '__file__', None)
        if package is None or Path(package).resolve().parent != (FORK_BINDINGS / 'fujimod').resolve():
            raise EmulatorIdentityError('fujimod was already imported from %s before x100t_dev could select the approved fork'
                                        % package)
    else:
        bindings = str(FORK_BINDINGS)
        sys.path[:] = [bindings] + [p for p in sys.path if Path(p or '.').resolve() != FORK_BINDINGS.resolve()]
        importlib.invalidate_caches()
    spec = importlib.util.find_spec('fujimod')
    if spec is None or not spec.submodule_search_locations:
        raise EmulatorIdentityError('no fujimod package is importable')
    record = check_file(_native_file_of(spec.submodule_search_locations[0]))
    import fujimod._native as native       # loads only after the bytes were verified
    if Path(native.__file__).resolve() != Path(record['path']):
        raise EmulatorIdentityError('fujimod._native loaded from %s, not the verified %s' % (native.__file__, record['path']))
    _identity = record
    return _identity


def identity():
    if _identity is None:
        raise EmulatorIdentityError('the emulator identity has not been selected in this process')
    return dict(_identity)
