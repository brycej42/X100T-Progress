# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 §2: read-only upstream review (X100T_M84_UPSTREAM_REVIEW.md). For each pull request of the private upstream repository named by
the M84 brief, saves `gh pr view` metadata (state, heads, files, commits, body, comments, reviews) and `gh pr diff`
into reports/m84-prov/upstream/pr<N>/. Read-only GitHub API calls only: no clone or checkout is modified and nothing
is posted. Observed heads from the brief are compared with the current heads."""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import PROV  # noqa: E402  (installs the guard)

REPO = 'the private upstream repository'
PRS = [3833, 4066, 4056, 3591, 3963, 3973, 4042, 3628, 4011, 3953, 3867, 4087, 3952]
OBSERVED = {3833: '83cfa0a5b383c88d6959cb5e03d3ea314c6dfe4d', 4066: '97fe57c639a2d903f4fe3e566b0c440f532a4dc5',
            4056: '322d91b89d96b3d3a916e1218d16a42c8940f70d'}
FIELDS = ('number,title,state,isDraft,mergedAt,closedAt,createdAt,updatedAt,headRefName,headRefOid,baseRefName,'
          'baseRefOid,author,additions,deletions,changedFiles,files,commits,body,comments,reviews,mergeCommit,url')


def gh(*args):
    r = subprocess.run(['gh', *args], capture_output=True, timeout=600)
    if r.returncode:
        raise SystemExit('gh failed: %s %s' % (' '.join(args), r.stderr.decode(errors='replace')[:500]))
    return r.stdout


def main():
    out = PROV / 'upstream'
    summary = {}
    for n in PRS:
        d = out / f'pr{n}'
        d.mkdir(parents=True, exist_ok=True)
        meta = json.loads(gh('pr', 'view', str(n), '--repo', REPO, '--json', FIELDS))
        (d / 'view.json').write_bytes((json.dumps(meta, indent=1) + '\n').encode())
        try:
            diff = gh('pr', 'diff', str(n), '--repo', REPO)
            (d / 'pr.diff').write_bytes(diff)
            too_large = False
        except SystemExit as e:
            if 'too_large' not in str(e) and 'exceeded the maximum number of files' not in str(e):
                raise
            # GitHub refuses diffs of more than 300 files: the files API lists every file (patches for small ones)
            files = gh('api', '--paginate', f'repos/{REPO}/pulls/{n}/files?per_page=100')
            (d / 'files.json').write_bytes(files)
            diff, too_large = b'', True
        summary[n] = dict(title=meta['title'], state=meta['state'], draft=meta['isDraft'], merged=meta['mergedAt'],
                          closed=meta['closedAt'], updated=meta['updatedAt'], head=meta['headRefOid'],
                          head_branch=meta['headRefName'], base=meta['baseRefName'], author=(meta.get('author') or {}).get('login'),
                          files=meta['changedFiles'], additions=meta['additions'], deletions=meta['deletions'],
                          commits=len(meta['commits']), diff_bytes=len(diff), diff_too_large=too_large,
                          observed=OBSERVED.get(n), head_matches_observed=(meta['headRefOid'] == OBSERVED[n]) if n in OBSERVED else None)
        print(n, summary[n]['state'], summary[n]['head'][:12], summary[n]['title'][:80], flush=True)
    (out / 'summary.json').write_bytes((json.dumps(dict(fetched=time.strftime('%Y-%m-%d %H:%M:%S %z'), repo=REPO, prs=summary),
                                                    indent=1) + '\n').encode())


if __name__ == '__main__':
    main()
