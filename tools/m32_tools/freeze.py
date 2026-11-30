# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 Gate 0: content snapshot of the inputs the regression reads, taken before and after a run to prove the workspace
stayed frozen. Covers top-level docs, src/, mod/, tests/, records/, reports/*_tools, reports/*-prov and every
reports/custom-run/*/run.json. __pycache__ and pytest temp directories are excluded. Offline. No camera."""
import hashlib
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]


def files():
    out = list(DEV.glob('*.md')) + list(DEV.glob('*.py')) + list(DEV.glob('*.sh')) + list(DEV.glob('*.toml'))
    for d in ['src', 'mod', 'tests', 'records'] + [p.relative_to(DEV).as_posix() for p in (DEV / 'reports').glob('m*_tools')] + \
             [p.relative_to(DEV).as_posix() for p in (DEV / 'reports').glob('m*-prov')]:
        out += [p for p in (DEV / d).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    out += list((DEV / 'reports/custom-run').glob('*/run.json'))
    return sorted(set(out))


def snapshot():
    snap = {}
    for p in files():
        h = hashlib.sha256()
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
        snap[p.relative_to(DEV).as_posix()] = h.hexdigest()
    return snap


if __name__ == '__main__':
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit('refusing to overwrite %s' % out)
    s = snapshot()
    out.write_text(json.dumps(s, indent=0, sort_keys=True))
    print(len(s), 'files')
