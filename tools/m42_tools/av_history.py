# SPDX-License-Identifier: GPL-2.0-or-later
"""M42: history of the faulthandler "Windows fatal exception: access violation" reports in saved regression logs.
For each log: the count, the innermost Python frame, and the test that was running. Read only. Writes
reports/m42-prov/av_history.json.

Usage: python reports/m42_tools/av_history.py"""
import collections
import json
import re
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
MARK = 'Windows fatal exception: access violation'
FRAME = re.compile(r'File "([^"]+)", line (\d+) in (\S+)')


def analyse(path):
    text = path.read_text(encoding='utf-8', errors='replace')
    blocks = text.split(MARK)[1:]
    inner, tests, threads = collections.Counter(), collections.Counter(), collections.Counter()
    for block in blocks:
        stack = block.split('\n\n')[1] if '\n\n' in block else block
        thread = re.search(r'(Current thread|Thread) (0x[0-9a-f]+)', block)
        threads[thread[2] if thread else None] += 1
        frames = FRAME.findall(stack)
        if frames:
            f = frames[0]
            inner['%s:%s %s' % (Path(f[0].replace('\\', '/')).name, f[1], f[2])] += 1
        test = [f for f in frames if '/tests/' in f[0].replace('\\', '/')]
        tests['%s::%s' % (Path(test[0][0].replace('\\', '/')).name, test[0][2]) if test else 'no test frame'] += 1
    passed = re.findall(r'^(\d+ passed.*)$', text, re.M)
    return dict(log=path.relative_to(DEV).as_posix(), count=len(blocks), result=passed[-1] if passed else None,
                innermost=dict(inner), tests=dict(tests), distinct_threads=len(threads))


def main():
    logs = sorted((DEV / 'reports').glob('m*-prov/**/pytest*.log'), key=lambda p: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', p.as_posix())])
    rows = [analyse(p) for p in logs]
    (DEV / 'reports/m42-prov/av_history.json').write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r['log'], r['count'], r['result'])


if __name__ == '__main__':
    main()
