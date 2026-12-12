# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: compare runs made with the same steps on two plans, file by file: every saved card file (save*/), every
screenshot (s*.png) and the PEEK results in report.json. Read only.

    python reports/m76_tools/pair_compare.py QUAL OUT.json NAME_A:NAME_B ...
"""
import hashlib, json, sys
from pathlib import Path


def files(run):
    out = {}
    for p in sorted(run.rglob('*')):
        if p.is_file() and (p.suffix.lower() == '.png' or any(part.startswith('save') for part in p.relative_to(run).parts[:-1])):
            out[p.relative_to(run).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def peeks(run):
    report = json.loads((run / 'report.json').read_text())
    return [(e.get('address'), e.get('hex') or e.get('data')) for e in report.get('peeks', [])] if isinstance(report, dict) else []


def main(qual, out, pairs):
    qual, result = Path(qual), {}
    for pair in pairs:
        a, b = pair.split(':')
        fa, fb = files(qual / a), files(qual / b)
        differ = sorted(k for k in set(fa) | set(fb) if fa.get(k) != fb.get(k))
        card = sorted(k for k in fa if k.startswith('save'))
        result[pair] = dict(files=len(fa), card_files=card, differ=differ, peeks_equal=peeks(qual / a) == peeks(qual / b),
                            peeks=len(peeks(qual / a)))
        print(pair, 'files', len(fa), 'card', len(card), 'differ', differ[:6], 'peeks equal', result[pair]['peeks_equal'])
    Path(out).write_text(json.dumps(result, indent=1))


main(sys.argv[1], sys.argv[2], sys.argv[3:])
