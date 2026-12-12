# SPDX-License-Identifier: GPL-2.0-or-later
"""M69: copy the experimental-emulator evidence into reports/m69-prov/experimental, as M66 did: every file of the M69 runs
under 1 MB (reports, logs, step and argument files, card files, JPEGs, screenshots); larger files (RAFs, card images)
stay in place and are listed with their SHA-256 and size in left-off-large.sha256. Refuses to overwrite the target.

Sources: m59-experimental/m60/qual69w (Track B wireless menus, module command history) -> qual69w/;
         m59-experimental/m60/qual69s (Track D sensor scene and shutter series) -> qual69s/;
         m59-experimental/m60/qual69e (Track E Fn/Q, quick menu and eye-sensor input) -> qual69e/.
Usage: python reports/m69_tools/copy_experimental.py"""
import hashlib
import shutil
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
M60 = DEV.parents[2] / 'm59-experimental/m60'
OUT = DEV / 'reports/m69-prov/experimental'
LIMIT = 1 << 20


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    large, copied = [], 0
    for name in ('qual69w', 'qual69s', 'qual69e'):
        src = M60 / name
        for p in sorted(src.rglob('*')):
            if not p.is_file():
                continue
            rel = p.relative_to(M60)
            if p.stat().st_size >= LIMIT:
                large.append('%s  %s (%d bytes)' % (sha(p), rel.as_posix(), p.stat().st_size))
                continue
            target = OUT / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            copied += 1
    (OUT / 'left-off-large.sha256').write_bytes(('\n'.join(large) + '\n').encode())
    print(copied, 'copied;', len(large), 'large files listed')


if __name__ == '__main__':
    main()
