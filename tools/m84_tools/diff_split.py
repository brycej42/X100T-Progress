# SPDX-License-Identifier: GPL-2.0-or-later
"""M84: split a saved pull-request diff (reports/m84-prov/upstream/pr<N>/pr.diff) by file. `list` prints each file's
added/removed line counts (optionally filtered by a regular expression); `added` writes the added side of matching
files (the new file's text for files the PR creates) under reports/m84-prov/upstream/pr<N>/added/ for reading."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import PROV  # noqa: E402  (installs the guard)


def files(n):
    text = (PROV / f'upstream/pr{n}/pr.diff').read_text(encoding='utf-8', errors='replace')
    out = {}
    for chunk in re.split(r'^diff --git ', text, flags=re.M)[1:]:
        m = re.match(r'a/(\S+) b/(\S+)', chunk)
        path = m.group(2)
        lines = chunk.split('\n')
        add = [l[1:] for l in lines if l.startswith('+') and not l.startswith('+++')]
        rem = [l[1:] for l in lines if l.startswith('-') and not l.startswith('---')]
        out[path] = dict(add=add, rem=rem, new='new file mode' in chunk[:400], chunk=chunk)
    return out


if __name__ == '__main__':
    stage, n = sys.argv[1], int(sys.argv[2])
    pat = re.compile(sys.argv[3] if len(sys.argv) > 3 else '.')
    fs = files(n)
    for path, f in fs.items():
        if not pat.search(path):
            continue
        if stage == 'list':
            print(f"{len(f['add']):7d} +  {len(f['rem']):6d} -  {'NEW ' if f['new'] else '    '}{path}")
        elif stage == 'added':
            dst = PROV / f'upstream/pr{n}/added' / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(('\n'.join(f['add']) + '\n').encode('utf-8'))
            print('wrote', dst.relative_to(PROV))
        elif stage == 'hunks':
            dst = PROV / f'upstream/pr{n}/hunks' / (path + '.diff')
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(f['chunk'].encode('utf-8'))
            print('wrote', dst.relative_to(PROV))
