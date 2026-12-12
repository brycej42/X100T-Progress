# SPDX-License-Identifier: GPL-2.0-or-later
"""M78 section 31: compare (only) a private upstream change's proposed X100T rows for ETERNA, BLEACH BYPASS, NOSTALGIC NEG. and REALA
ACE (commit e0374fc1560b, decomp/mods/film-sims/tests/golden/remapped-films.json, read from the local diff
upstream-m78-src/pr2678-e0374fc1.diff) with the rows our mod compiles (film_processing_mod.recipes_source: M52's
relative-to-PROVIA transfer). Nothing is integrated or changed. Writes reports/m78-prov/calibration/compare.json.

    python reports/m78_tools/calibration_compare.py"""
import json
import re
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
DIFF = Path('<HOME>/Documents/Fuji-X100T/upstream-m78-src/pr2678-e0374fc1.diff')
OUT = DEV / 'reports/m78-prov/calibration/compare.json'
NAMES = {'eterna': 'ETERNA', 'bleach-bypass': 'BLEACH BYPASS', 'nostalgic-neg': 'NOSTALGIC NEG.', 'reala-ace': 'REALA ACE'}


def upstream_rows():
    added = ''.join(line[1:] for line in DIFF.read_text().splitlines() if line.startswith('+') and not line.startswith('+++'))
    rows = {}
    for m in re.finditer(r'\{"slug": "([a-z-]+)",\s*"matrix": (\[[^\]]*\]), "chroma": (\[[^\]]*\]),\s*"segments": (\[[^\]]*\]),'
                         r'\s*"points": (\[[^\]]*\])\}', added):
        rows[m.group(1)] = dict(matrix=json.loads(m.group(2)), chroma=json.loads(m.group(3)), segments=json.loads(m.group(4)),
                                points=json.loads(m.group(5)))
    return rows


def ours():
    from x100t_dev import film_processing_mod
    _, profiles = film_processing_mod.recipes_source()
    rows = {}
    for p in profiles:
        if p.get('transfer') == 'relative to PROVIA (M52)':
            rows[p['source_enum']] = dict({k: list(p[k]) for k in ('matrix', 'chroma', 'segments', 'points')},
                                      name=p.get('name') or p.get('label'))
    return rows


def main():
    up, local = upstream_rows(), ours()
    if len(up) != 4 or len(local) != 4:
        raise SystemExit(f'expected four rows each: upstream {sorted(up)}, ours {sorted(local)}')
    # Our rows are keyed by the X100VI source enum; each upstream film is matched to the nearest matrix, and the
    # match must be one-to-one (checked below, and against the profile names in the output).
    result = {}
    keys = sorted(local)
    for slug in NAMES:
        best = min(keys, key=lambda k: sum(abs(a - b) for a, b in zip(local[k]['matrix'], up[slug]['matrix'])))
        o = {k: v for k, v in local[best].items() if k != 'name'}
        u = up[slug]
        result[NAMES[slug]] = dict(our_source_enum=best, our_name=local[best]['name'], upstream=u, ours=o,
                                   matrix_max_abs=max(abs(a - b) for a, b in zip(o['matrix'], u['matrix'])),
                                   chroma_max_abs=max(abs(a - b) for a, b in zip(o['chroma'], u['chroma'])),
                                   segments_equal=o['segments'] == u['segments'],
                                   points_max_abs=max(abs(a - b) for a, b in zip(o['points'], u['points'])),
                                   identical=o == u)
    if len({r['our_source_enum'] for r in result.values()}) != 4:
        raise SystemExit('film matching is ambiguous')
    OUT.write_text(json.dumps(dict(upstream='a private upstream change e0374fc1560b (draft, unreviewed, no camera comparison)',
                                   films=result), indent=1) + '\n')
    for n, r in result.items():
        print(n, 'enum', r['our_source_enum'], r['our_name'], 'identical', r['identical'], 'matrix', r['matrix_max_abs'], 'chroma',
              r['chroma_max_abs'], 'segments', r['segments_equal'], 'points', r['points_max_abs'])


if __name__ == '__main__':
    main()
