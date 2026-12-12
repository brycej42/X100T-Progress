# SPDX-License-Identifier: GPL-2.0-or-later
"""M69 Track A: look for byte-exact preserved copies of drifted sealed files, by SHA-256, among files with the same
basename under the given search roots (read only). Updates OUT/prefix-sweep.json rows with `copy` (the path found).

    python reports/m69_tools/copy_search.py OUT_DIR ROOT [ROOT...]"""
import hashlib
import json
import os
import sys
from pathlib import Path


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    out = Path(sys.argv[1])
    sweep = json.loads((out / 'prefix-sweep.json').read_text())
    names = {Path(r['path']).name for rows in sweep.values() for r in rows if not r['recovered']}
    index = {}
    for root in sys.argv[2:]:
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'target', '__pycache__')]
            for f in files:
                if f in names:
                    p = Path(dirpath) / f
                    try:
                        if p.stat().st_size < 64 << 20:
                            index.setdefault(sha(p), str(p))
                    except OSError:
                        pass
    found = 0
    for rows in sweep.values():
        for r in rows:
            if not r['recovered'] and r['expected'] in index:
                r['copy'] = index[r['expected']]
                found += 1
    (out / 'prefix-sweep.json').write_text(json.dumps(sweep, indent=1))
    left = sum(1 for rows in sweep.values() for r in rows if not r['recovered'] and 'copy' not in r)
    print('indexed', len(index), 'copies found', found, 'still unrecovered', left)


if __name__ == '__main__':
    main()
