# SPDX-License-Identifier: GPL-2.0-or-later
"""Search all branch history: paths that left or never reached main, and commit subjects by topic."""
import collections
import json
import re
import subprocess

from .stock_image import ROOT

OUTPUT = ROOT / '.tools/x100t-dev/reports/audit/history.json'
TOPICS = {
    'x100t': r'x100t|x-?100 ?t\b',
    'boot': r'boot rom|sd.?boot|bootloader|first.?stage|loader|boot (hang|fail)|cold start',
    'recovery': r'recover|rollback|unbrick|brick|service mode|ff80|jig|green.?led',
    'memory': r'\bmpu\b|memory map|safe region|mod region|spare memory|heap|allocator|capture arena|overlay arena|cache coheren',
    'failure': r'camera (hung|hang|fail|crash|lock)|hard.?fault|data abort|prefetch abort|watchdog|bricked|won.t boot|does not boot',
    'dual-core': r'core ?1|second core|dual.?core|cpu1|secondary core',
    'raw-conversion': r'raw conver|raf (input|load|decode)|raw development',
    'face': r'face (detect|result|latency)|fff14|irq ?47',
    'dial': r'command dial|rear dial|encoder|quadrature|relative_encoder',
    'film-roll': r'film roll|frame count|roll mode',
}


def git(*argv):
    return subprocess.run(['git', *argv], cwd=ROOT, capture_output=True, text=True, encoding='utf8', errors='replace').stdout


def main():
    now = set(git('ls-tree', '-r', '--name-only', 'origin/main').splitlines())
    ever = collections.Counter()
    for path in git('log', '--all', '--remotes', '--no-renames', '--name-only', '--format=', '--diff-filter=AM', '--', 'research', 'decomp/mods', 'tools', 'emulator', 'native').splitlines():
        if path:
            ever[path] += 1
    gone = sorted(p for p in ever if p not in now)
    gone_research = [p for p in gone if p.startswith('research/') and p.endswith('.md')]
    gone_modules = collections.Counter(p.split('/')[2] if not p.startswith('decomp/mods/lib/') else 'lib/' + p.split('/')[3] for p in gone if p.startswith('decomp/mods/') and p.count('/') >= 3)
    subjects = git('log', '--all', '--remotes', '--format=%h\t%ad\t%an\t%s', '--date=short').splitlines()
    topics = {}
    for name, pattern in TOPICS.items():
        regex = re.compile(pattern, re.I)
        topics[name] = [line for line in subjects if regex.search(line.split('\t', 3)[-1])]
    report = dict(commits=len(subjects), ever=len(ever), gone=len(gone), gone_research=gone_research, gone_modules=gone_modules.most_common(120),
                  topics={k: v[:400] for k, v in topics.items()}, topic_counts={k: len(v) for k, v in topics.items()})
    OUTPUT.write_text(json.dumps(report, indent=0))
    print(report['commits'], report['ever'], report['gone'], len(gone_research), report['topic_counts'])
    print('\n'.join(gone_research[:90]))
    print(gone_modules.most_common(50))
    for key in ('x100t', 'failure', 'recovery'):
        print('==', key)
        for line in topics[key][:32]:
            print(line[:112])


if __name__ == '__main__':
    main()
