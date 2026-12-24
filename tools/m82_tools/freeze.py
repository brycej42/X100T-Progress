# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 (from M81): freeze snapshot of the regression inputs, in M38's form (relative path -> SHA-256): M77's scope (top-level *.md,
*.json, *.py and *.sh, and mod/, records/, reports/, src/ and tests/) plus adapted/ (the copied engines, VIGNETTE's and SMOOTH SKIN's
included) and experimental/ (the loader and runner, builds 6-10 registered; M82 tools and evidence).

    python reports/m82_tools/freeze.py OUT.json"""
import hashlib
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main(out):
    files = [p for ext in ('md', 'json', 'py', 'sh') for p in DEV.glob('*.' + ext)]
    for d in ('adapted', 'experimental', 'mod', 'records', 'reports', 'src', 'tests'):
        files += [p for p in (DEV / d).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    snap = {p.relative_to(DEV).as_posix(): sha(p) for p in sorted(set(files))}
    Path(out).write_text(json.dumps(snap, indent=0))
    Path(out).with_suffix('.txt').write_text('%d files\n' % len(snap))


if __name__ == '__main__':
    main(sys.argv[1])
