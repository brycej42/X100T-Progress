# SPDX-License-Identifier: GPL-2.0-or-later
"""Seals that archive content (M69, X100T_M69_HISTORICAL_INTEGRITY.md).

Seals m19-end to m68-end recorded only SHA-256 manifests of paths in the mutable development tree, so verifying an old
seal compared its hashes with today's files. A snapshot seal also stores every sealed file's bytes, once per distinct
content, under `objects/<first two hex digits>/<sha256>` in the seal directory:

* copies are written as new files (never hard links or symbolic links), checked after writing, and made read-only;
* a symbolic link in the input set is refused;
* `sources.sha256` keeps the established form (`<sha256> *./<path relative to the development root>`);
* `verify()` reads only the seal directory: every manifest entry is checked against its archived object, so the
  result does not depend on the live tree. `drift()` separately reports live files that differ from the seal;
* logs (`verify.log`, generation logs) are written beside the manifest and are never in it.

M77 output isolation (X100T_M77_REGRESSION_RECONCILIATION.md). M70 and M76 each sealed the seal's own output file,
empty while the file list was built, because the caller's shell redirected output into the hashed tree; the caller's
guard checked file-name extensions. `write()` now refuses, whatever the names:

* any input inside the seal directory or its staging directory (a seal cannot include itself or its manifest);
* any input that is the same file as this process's standard output or standard error, or as a path given in
  `outputs` (the seal's and the verifier's logs);
* any input whose size or modification time changed while the seal was written, re-checked after standard output and
  standard error are flushed (a file still being written, by this process or another, is not completed evidence).

The seal is built in `<seal>.partial` and renamed only after every check passes; a refused seal stays there.
"""
import hashlib
import os
import stat
import sys
from pathlib import Path

LOGS = ('verify.log', 'seal.log')


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def object_path(seal, digest):
    return Path(seal) / 'objects' / digest[:2] / digest


def _streams():
    out = []
    for stream in (sys.stdout, sys.stderr):
        try:
            out.append(os.fstat(stream.fileno()))
        except (AttributeError, OSError, ValueError):
            pass
    return out


def _state(p):
    st = os.stat(p)
    return st.st_size, st.st_mtime_ns


def isolation_problems(seal, files, outputs=()):
    """The inputs a seal must refuse before hashing (see the module notes); returns (path, reason) pairs."""
    seal = Path(seal).resolve()
    staging = seal.with_name(seal.name + '.partial')
    streams = _streams()
    named = [os.stat(o) for o in outputs if Path(o).exists()]
    problems = []
    for p in files:
        p = Path(p)
        r = p.resolve()
        if r == seal or seal in r.parents or r == staging or staging in r.parents:
            problems.append((p, 'inside the seal directory'))
            continue
        st = os.stat(p)
        if any(os.path.samestat(st, o) for o in streams):
            problems.append((p, 'is this process\'s standard output or standard error'))
        elif any(os.path.samestat(st, o) for o in named):
            problems.append((p, 'is a seal or verification output'))
    return problems


def write(seal, root, files, outputs=()):
    """Archive `files` (paths under `root`) into the new directory `seal`; return the manifest lines written.
    `outputs`: log paths the caller writes for this seal or its verification, which must not be inputs."""
    seal, root = Path(seal), Path(root).resolve()
    staging = seal.with_name(seal.name + '.partial')
    if seal.exists() or staging.exists():
        raise FileExistsError(f'refusing to overwrite {seal}')
    files = [Path(p) for p in files]
    problems = isolation_problems(seal, files, outputs)
    if problems:
        raise ValueError('refusing to seal: ' + '; '.join(f'{p} ({why})' for p, why in problems))
    before = {p: _state(p) for p in files}
    staging.mkdir(parents=True, exist_ok=False)
    lines = []
    for p in files:
        if p.is_symlink():
            raise ValueError(f'refusing to seal a symbolic link: {p}')
        rel = p.resolve().relative_to(root).as_posix()
        data = p.read_bytes()
        digest = _digest(data)
        target = object_path(staging, digest)
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, 'xb') as f:
                f.write(data)
            if _digest(target.read_bytes()) != digest:
                raise OSError(f'archived copy of {rel} does not verify')
            os.chmod(target, stat.S_IREAD)
        if os.stat(target).st_nlink != 1 or os.path.samefile(target, p):
            raise OSError(f'archived copy of {rel} shares storage with its source')
        if len(data) != before[p][0]:
            raise ValueError(f'refusing to seal: {p} changed while it was read')
        lines.append(f'{digest} *./{rel}')
    (staging / 'sources.sha256').write_bytes(('\n'.join(lines) + '\n').encode())
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.flush()
        except (AttributeError, OSError, ValueError):
            pass
    changed = [p for p in files if not p.exists() or _state(p) != before[p]]
    if changed:
        raise ValueError('refusing to seal: changed while the seal was written: ' + ', '.join(map(str, changed)))
    staging.rename(seal)
    return lines


def manifest(seal):
    out = []
    for line in (Path(seal) / 'sources.sha256').read_bytes().decode('utf-8').splitlines():
        if line.strip():
            digest, path = line.rstrip('\r').split(' ', 1)
            out.append((digest, path.lstrip('*').removeprefix('./')))
    return out


def verify(seal):
    """Read-only: each manifest entry against its archived object. Returns dict(entries, ok, bad, missing)."""
    ok, bad, missing = 0, [], []
    entries = manifest(seal)
    for digest, path in entries:
        target = object_path(seal, digest)
        if not target.exists():
            missing.append(path)
        elif _digest(target.read_bytes()) != digest:
            bad.append(path)
        else:
            ok += 1
    return dict(entries=len(entries), ok=ok, bad=bad, missing=missing)


def drift(seal, root):
    """Read-only: live files under `root` that differ from (or are missing against) the seal."""
    changed, missing = [], []
    for digest, path in manifest(seal):
        p = Path(root) / path
        if not p.exists():
            missing.append(path)
        elif _digest(p.read_bytes()) != digest:
            changed.append(path)
    return dict(changed=changed, missing=missing)


def restore(seal, path, destination):
    """Write the archived bytes of `path` to `destination` (a new file; never the live path's own location)."""
    for digest, p in manifest(seal):
        if p == path:
            Path(destination).parent.mkdir(parents=True, exist_ok=True)
            with open(destination, 'xb') as f:
                f.write(object_path(seal, digest).read_bytes())
            return destination
    raise KeyError(path)
