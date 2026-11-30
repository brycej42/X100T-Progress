# SPDX-License-Identifier: GPL-2.0-or-later
"""M31: write records/m31-end (integrity snapshot). Refuses to overwrite an existing record directory.

Hashes (LF line endings): every top-level *.md report and standing doc, reports/m31_tools, reports/m31-prov
(recursively), the M31 tests and conftest, hide_films_page.py, recipe_exif.py, recipe_editor.py, still_effects.py, and
the m31-* run.json files. Reads Jake's
checkout with read-only git commands only (no optional locks). Offline. No camera."""
import hashlib
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OUT = DEV / 'records/m31-end'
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
    files += sorted(p for p in (DEV / 'reports/m31_tools').glob('*.py'))
    files += sorted(p for p in (DEV / 'reports/m31-prov').rglob('*') if p.is_file())
    files += [DEV / 'tests' / n for n in ('test_m31_gates.py', 'test_m31_features.py', 'test_m31_scenarios.py', 'conftest.py')]
    files += [DEV / 'src/x100t_dev' / n for n in ('hide_films_page.py', 'recipe_exif.py', 'recipe_editor.py', 'still_effects.py')]
    files += sorted(p for p in (DEV / 'reports/custom-run').glob('m31-*/run.json'))
    OUT.mkdir(parents=True)
    lines = ['%s *./%s' % (sha(p), p.relative_to(DEV).as_posix()) for p in files]
    (OUT / 'sources.sha256').write_bytes(('\n'.join(lines) + '\n').encode())     # LF, unlike m26-end
    (OUT / 'status.txt').write_bytes(git('status', '--porcelain').encode())
    (OUT / 'state.txt').write_bytes(('jake-checkout HEAD %s\njake-checkout origin/main %s\n'
                                   % (git('rev-parse', 'HEAD').strip(), git('rev-parse', 'origin/main').strip())).encode())
    (OUT / 'submodules.txt').write_bytes(git('submodule', 'status').encode())
    import capstone
    import pytest
    (OUT / 'tools.txt').write_bytes(('Python %s\ncapstone %s\npytest %s\n'
                                   % (sys.version.split()[0], capstone.__version__, pytest.__version__)).encode())
    print(len(lines), 'files hashed into', OUT)


if __name__ == '__main__':
    main()
