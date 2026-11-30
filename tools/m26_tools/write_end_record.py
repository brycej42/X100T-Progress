# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 8: write records/m26-end (integrity snapshot). Refuses to overwrite an existing record directory.

Hashes: every top-level *.md report and standing doc, reports/m26_tools, reports/m26-prov (recursively), the M26 tests
and conftest, the recipe editor, the modified effect_records.py, and the recipe-recall run.json files. Reads Jake's
checkout with read-only git commands only (no optional locks). Offline. No camera."""
import hashlib
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OUT = DEV / 'records/m26-end'
JAKE = Path(r'<PRIVATE_CHECKOUT>')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(['git', '--no-optional-locks', '-C', str(JAKE), *args], capture_output=True, text=True,
                          check=True).stdout


def main():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    files = sorted(DEV.glob('*.md'))
    files += sorted(p for p in (DEV / 'reports/m26_tools').glob('*.py'))
    files += sorted(p for p in (DEV / 'reports/m26-prov').rglob('*') if p.is_file())
    files += [DEV / 'tests' / n for n in ('test_m26_analysis.py', 'test_m26_recipe_recall.py', 'conftest.py')]
    files += [DEV / 'src/x100t_dev/recipe_editor.py', DEV / 'reports/m22_tools/effect_records.py']
    files += sorted(p for p in (DEV / 'reports/custom-run').glob('m26-ed-*/run.json'))
    OUT.mkdir(parents=True)
    lines = ['%s *./%s' % (sha(p), p.relative_to(DEV).as_posix()) for p in files]
    (OUT / 'sources.sha256').write_text('\n'.join(lines) + '\n')
    (OUT / 'status.txt').write_text(git('status', '--porcelain'))
    (OUT / 'state.txt').write_text('jake-checkout HEAD %s\njake-checkout origin/main %s\n'
                                   % (git('rev-parse', 'HEAD').strip(), git('rev-parse', 'origin/main').strip()))
    (OUT / 'submodules.txt').write_text(git('submodule', 'status'))
    import capstone
    import pytest
    (OUT / 'tools.txt').write_text('Python %s\ncapstone %s\npytest %s\n'
                                   % (sys.version.split()[0], capstone.__version__, pytest.__version__))
    print(len(lines), 'files hashed into', OUT)


if __name__ == '__main__':
    main()
