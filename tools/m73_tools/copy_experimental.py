# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: copy the experimental-emulator evidence into reports/m73-prov/experimental, as M70 and M72 did: every file of the M73
runs under 1 MB (reports, logs, step and argument files, scenes, screenshots); larger files (bus and memory watches,
RAFs, JPEGs over the limit) stay in place and are listed with their SHA-256 and size in left-off-large.sha256. Refuses
to overwrite the target.

Source (m59-experimental/m60 -> the same name): qual73, every M73 run: key dumps and watches, the plan-c / plan-d RAW
pair, navigation probes, the DR / ISO / film / RAW qualification, Q command-dial and settings runs, the recipe cursor
runs (plan-e failed attempt kept, plan-f), the plan-f identity pairs and the NR traces.
Usage: python reports/m73_tools/copy_experimental.py"""
import hashlib
import shutil
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
M60 = DEV.parents[2] / 'm59-experimental/m60'
OUT = DEV / 'reports/m73-prov/experimental'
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
    for name in ('qual73',):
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
