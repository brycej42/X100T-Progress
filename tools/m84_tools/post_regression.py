# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 (copied from M83's post_regression.py): checks after a regression run, written into its output directory.

faults.txt: handled Unicorn reports and correction activations (m42_tools.av_history) for the M83 final regression (the M83 baseline) and this run.
taylor-check.txt: adapted/taylor and adapted/x100t/halation against records/m83-end/sources.sha256.
tone-check.txt: adapted/upstream-m78/tone-effects (the copied VIGNETTE engine) against its SHA256SUMS.
jake-status.txt, jake-status-diff.txt: Jake's checkout (read-only git, no optional locks) against records/m83-end.
Usage: python reports/m84_tools/post_regression.py reports/m84-prov/final"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
import m84_tools  # noqa: E402,F401  (installs the write guard)
from m42_tools import av_history  # noqa: E402

JAKE = Path(r'<PRIVATE_CHECKOUT>')
RECORD = DEV / 'records/m83-end'
TONE = DEV / 'adapted/upstream-m78/tone-effects'
ENGINES = ('adapted/taylor', 'adapted/x100t/halation')


def git(*args):
    return subprocess.run(['git', '--no-optional-locks', '-C', str(JAKE), *args], capture_output=True, text=True,
                          check=True, env={**__import__('os').environ, 'GIT_NO_LAZY_FETCH': '1'}).stdout


def main():
    out = Path(sys.argv[1]).resolve()
    lines = []
    for p in (DEV / 'reports/m83-prov/final/pytest.log', out / 'pytest.log'):
        lines.append(json.dumps(av_history.analyse(p), default=str))
    (out / 'faults.txt').write_text('\n'.join(lines) + '\n')

    sealed = {}
    for line in (RECORD / 'sources.sha256').read_text().splitlines():
        digest, path = line.strip('\r').split(' *./', 1)
        if path.startswith(tuple(d + '/' for d in ENGINES)):
            sealed[path] = digest
    files = sorted(p for d in ENGINES for p in (DEV / d).rglob('*') if p.is_file())
    names = [p.relative_to(DEV).as_posix() for p in files]
    changed = [n for n, p in zip(names, files) if sealed.get(n) != hashlib.sha256(p.read_bytes()).hexdigest()]
    missing = sorted(set(sealed) - set(names))
    (out / 'taylor-check.txt').write_text('%d files, %d sealed, changed %s, missing %s\n' % (len(files), len(sealed), changed, missing))

    tone = []
    for line in (TONE / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.strip().split(' *', 1)
        if hashlib.sha256((TONE / name).read_bytes()).hexdigest() != digest:
            tone.append(name)
    (out / 'tone-check.txt').write_text('tone-effects: %d listed, changed %s\n' % (len((TONE / 'SHA256SUMS').read_text().splitlines()), tone))

    status = git('status', '--porcelain')
    (out / 'jake-status.txt').write_text(status)
    same = status == (RECORD / 'status.txt').read_text()
    state = 'HEAD %s\norigin/main %s\n' % (git('rev-parse', 'HEAD').strip(), git('rev-parse', 'origin/main').strip())
    (out / 'jake-status-diff.txt').write_text(state + ('status identical to records/m83-end\n' if same else 'STATUS DIFFERS from records/m83-end\n'))
    print((out / 'faults.txt').read_text(), (out / 'taylor-check.txt').read_text(), (out / 'tone-check.txt').read_text(),
          (out / 'jake-status-diff.txt').read_text())


if __name__ == '__main__':
    main()
