# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 write boundary (X100T_M83_ARCHIVE_PROTECTION.md): evidence that belongs to a sealed milestone is a read-only
input. M82 imported M81's `pipeline_runs.peek()`, which rewrote `reports/m81-prov/pipeline/peek.json` (identical bytes,
new modification time); this module makes that class of write fail instead of happening silently.

Protected, for every milestone N below the current one (resolved real paths, so `..`, symlinks and junctions that lead
into these places are refused too):

* `records/**` except the current milestone's own seal directory and its staging siblings (`records/mC-end*`);
* `reports/mN-prov/**` and `reports/mN_tools/**` (also the older `reports/mN-*` directories of the same milestone);
* `X100T_MN_*.md` (the milestone's published reports);
* `reports/custom-run/mN-*` (historical run directories and their `.log`/`.exit` files);
* `m59-experimental/mN/**`, except paths whose component under that directory names a current-milestone output
  (`mC-*`, `qualC*`), which is how the shared runners in `m59-experimental/m60` place new runs.

`install(current)` adds a process-wide audit hook (it cannot be removed) that refuses, with PermissionError:
writing opens (mode `w`, `a`, `x`, `+`, or write/create/truncate/append flags), renames and replaces (either side),
removals, directory creation and removal, `utime`, `chmod`, `truncate`, links and symlinks whose new name is
protected, `shutil.rmtree`, and child processes whose `--output`/`--media-out`/`--save` argument is protected. A child
started with `X100T_WRITE_GUARD=C` in its environment installs the same hook through `shims/sitecustomize.py`.

`output_dir(current, *parts)` gives a tool its explicit destination inside `reports/mC-prov` and checks containment.
`snapshot(paths)` and `compare(before, after)` record size, modification time and (optionally) SHA-256 and tell
content changes from metadata-only changes."""
import hashlib
import os
import re
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
ROOT = DEV.parents[2]                       # <WORKSPACE ROOT>
EXPERIMENTAL = ROOT / 'm59-experimental'
ENV = 'X100T_WRITE_GUARD'

_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
_MILESTONE_DIR = re.compile(r'^m(\d+)(?:[-_].*)?$', re.IGNORECASE)
_REPORT = re.compile(r'^x100t_m(\d+)_.*\.md$', re.IGNORECASE)
_RUN = re.compile(r'^m(\d+)-', re.IGNORECASE)


def _real(path):
    return Path(os.path.normcase(os.path.realpath(os.fspath(path))))


def _parts_under(path, base):
    base = _real(base)
    try:
        return path.relative_to(base).parts
    except ValueError:
        return None


def _milestone(name, pattern=_MILESTONE_DIR):
    m = pattern.match(name)
    return int(m.group(1)) if m else None


def protected_reason(path, current, dev=DEV, experimental=EXPERIMENTAL):
    """Why a write to `path` would touch sealed evidence, or None. `path` is resolved first."""
    p = _real(path)
    parts = _parts_under(p, dev)
    if parts:
        head = parts[0]
        if head == 'records':
            if len(parts) == 1:
                return None                                      # listing or creating records/ itself is harmless
            own = f'm{current}-end'
            if parts[1] == own or parts[1].startswith(own + '.') or parts[1].startswith(own + '-'):
                return None
            return 'sealed record ' + '/'.join(parts[:2])
        if head == 'reports' and len(parts) >= 2:
            n = _milestone(parts[1])
            if n is not None and n < current:
                return f'milestone {n} evidence reports/{parts[1]}'
            if parts[1] == 'custom-run' and len(parts) >= 3:
                n = _milestone(parts[2], _RUN)
                if n is not None and n < current:
                    return f'milestone {n} run reports/custom-run/{parts[2]}'
        if len(parts) == 1:
            n = _milestone(head, _REPORT)
            if n is not None and n < current:
                return f'milestone {n} report {head}'
        return None
    parts = _parts_under(p, experimental)
    if parts:
        n = _milestone(parts[0])
        if n is not None and n < current:
            rest = parts[1:]
            if any(c.startswith((f'm{current}-', f'qual{current}')) for c in rest[:2]):
                return None
            return f'milestone {n} scratch m59-experimental/{"/".join(parts[:2])}'
    return None


def check(path, current, dev=DEV, experimental=EXPERIMENTAL):
    reason = protected_reason(path, current, dev, experimental)
    if reason:
        raise PermissionError(f'write guard (M{current}): refusing to modify {os.fspath(path)}: {reason}')


_check = check


def _is_write_open(mode, flags):
    if isinstance(mode, str) and any(c in mode for c in 'wax+'):
        return True
    return isinstance(flags, int) and bool(flags & _WRITE_FLAGS)


_OUTPUT_OPTIONS = ('--output', '--media-out', '--save', '--out')


def _hook_for(current, dev, experimental):
    def check(path, current):
        return _check(path, current, dev, experimental)

    def hook(event, args):
        if event == 'open':
            path, mode, flags = (tuple(args) + (None, None, None))[:3]
            if isinstance(path, (str, bytes, os.PathLike)) and _is_write_open(mode, flags):
                check(path, current)
        elif event in ('os.remove', 'os.rmdir', 'os.mkdir', 'os.utime', 'os.chmod', 'os.chown', 'os.truncate',
                       'shutil.rmtree'):
            if args and isinstance(args[0], (str, bytes, os.PathLike)):
                check(args[0], current)
        elif event in ('os.rename', 'os.link'):
            for a in args[:2]:
                if isinstance(a, (str, bytes, os.PathLike)):
                    check(a, current)
        elif event == 'os.symlink':
            if len(args) > 1 and isinstance(args[1], (str, bytes, os.PathLike)):
                check(args[1], current)
        elif event == 'subprocess.Popen':
            argv = args[1] if len(args) > 1 else []
            if isinstance(argv, (str, bytes)):        # Windows: one command line
                import shlex
                argv = [a.strip('"') for a in shlex.split(os.fsdecode(argv), posix=False)]
            argv = [os.fsdecode(a) if isinstance(a, (bytes, os.PathLike)) else str(a) for a in argv]
            for i, a in enumerate(argv[:-1]):
                if str(a) in _OUTPUT_OPTIONS:
                    check(argv[i + 1], current)
    return hook


def install(current, dev=DEV, experimental=EXPERIMENTAL):
    """Guard this process (and children started with the environment variable) for milestone `current`. Recorded on
    `sys` so the copy the shim loads by path and the package module share one hook."""
    already = getattr(sys, '_x100t_write_guard', None)
    if already is not None:
        if already != current:
            raise RuntimeError(f'write guard already installed for M{already}')
        return
    sys.addaudithook(_hook_for(current, Path(dev), Path(experimental)))
    os.environ[ENV] = str(current)
    sys._x100t_write_guard = current


def installed():
    return getattr(sys, '_x100t_write_guard', None)


def output_dir(current, *parts):
    """The current milestone's provenance directory (or a subdirectory), created, with containment checked."""
    base = _real(DEV / 'reports' / f'm{current}-prov')
    target = _real(base.joinpath(*parts))
    if target != base and base not in target.parents:
        raise PermissionError(f'output {target} escapes {base}')
    check(target, current)
    target.mkdir(parents=True, exist_ok=True)
    return target


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def snapshot(paths, hashes=True):
    """path -> [size, mtime_ns, sha256 or None] for every existing file."""
    out = {}
    for p in paths:
        p = Path(p)
        try:
            st = p.stat()
        except FileNotFoundError:
            continue
        out[p.as_posix()] = [st.st_size, st.st_mtime_ns, sha256(p) if hashes else None]
    return out


def compare(before, after):
    """Content changes (size or hash), metadata-only changes (same content, new mtime), added and missing files."""
    content, metadata = [], []
    for k, (size, mtime, digest) in before.items():
        if k not in after:
            continue
        size2, mtime2, digest2 = after[k]
        if size != size2 or (digest and digest2 and digest != digest2):
            content.append(k)
        elif mtime != mtime2:
            metadata.append(k)
    return dict(content=sorted(content), metadata=sorted(metadata), added=sorted(set(after) - set(before)),
                missing=sorted(set(before) - set(after)))


def protected_files(current, dev=DEV, experimental=EXPERIMENTAL, include_records_objects=False):
    """Every existing file the guard protects for `current` (records' archived objects only on request: the seal
    verification covers their content)."""
    out = []
    for p in sorted(dev.iterdir()):
        if p.is_file() and protected_reason(p, current, dev, experimental):
            out.append(p)
    for top in (dev / 'records', dev / 'reports'):
        for p in top.rglob('*'):
            if not p.is_file():
                continue
            if not include_records_objects and top.name == 'records' and 'objects' in p.relative_to(top).parts:
                continue
            if protected_reason(p, current, dev, experimental):
                out.append(p)
    return out
