# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: copy the experimental-emulator evidence into reports/m71-prov/experimental, as M70 did: every file of the M71
runs under 1 MB (reports, logs, step and argument files, scenes, screenshots); larger files (bus and memory watches,
RAFs, JPEGs over the limit) stay in place and are listed with their SHA-256 and size in left-off-large.sha256. Refuses
to overwrite the target.

Sources (m59-experimental/m60, each -> the same name): qual71w (bus transaction watches; includes the failed
m71-w-shot-base-envconflict attempt and the three prepared, unrun cases), qual71p (shadow write watches), qual71t
(gain-grid read watches).
Usage: python reports/m71_tools/copy_experimental.py"""
import hashlib
import shutil
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
M60 = DEV.parents[2] / 'm59-experimental/m60'
OUT = DEV / 'reports/m71-prov/experimental'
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
    for name in ('qual71w', 'qual71p', 'qual71t'):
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
