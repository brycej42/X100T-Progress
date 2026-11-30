# SPDX-License-Identifier: GPL-2.0-or-later
"""M39: write records/m39-end (integrity snapshot). Refuses to overwrite an existing record directory.

Hashes (LF line endings): every top-level *.md report and standing doc; EVERY reports/m*_tools/*.py ; reports/m39-prov recursively; tests/test_m39_*.py and conftest; src/x100t_dev
hide_films_page.py, recipe_exif.py, recipe_editor.py, still_effects.py, card_exchange.py; the mod files (unchanged in M39); and the m38-* run.json files and the power-off crash evidence (exit codes, probe traces, integrity and device-state files). Reads Jake's checkout with read-only git commands only (no optional locks).
Verifies the firmware before writing. Offline. No camera."""
import hashlib
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OUT = DEV / 'records/m39-end'
JAKE = Path(r'<PRIVATE_CHECKOUT>')
FIRMWARE = DEV.parents[1] / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
FIRMWARE_SHA = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'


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
    if FIRMWARE.stat().st_size != 53086984 or sha(FIRMWARE) != FIRMWARE_SHA:
        raise SystemExit('firmware does not verify')
    files = sorted(DEV.glob('*.md'))
    files += sorted(p for p in (DEV / 'reports').glob('m*_tools/*.py'))
    files += sorted(p for p in (DEV / 'reports/m39-prov').rglob('*') if p.is_file())
    files += sorted((DEV / 'tests').glob('test_m39_*.py')) + [DEV / 'tests/conftest.py']
    files += [DEV / 'src/x100t_dev' / n for n in ('hide_films_page.py', 'recipe_exif.py', 'recipe_editor.py', 'still_effects.py', 'card_exchange.py', 'recipe_library.py')]
    files += [DEV / 'mod' / n for n in ('x100t_fx_recipes.c', 'x100t_fx_profiles.c', 'x100t_fx_settings.h')]
    files += sorted(p for p in (DEV / 'reports/custom-run').glob('m39-*/run.json'))
    files += sorted(p for p in (DEV / 'reports/custom-run').glob('m39-*') if p.is_file() and (p.name.endswith(('.exit', '.trace.jsonl', '.integrity.json', '.events.jsonl', '.bus1-state.json', '.log')) or '.state-' in p.name))
    OUT.mkdir(parents=True)
    lines = ['%s *./%s' % (sha(p), p.relative_to(DEV).as_posix()) for p in files]
    (OUT / 'sources.sha256').write_bytes(('\n'.join(lines) + '\n').encode())
    (OUT / 'firmware.sha256').write_bytes(('%s  x100t-111 source update (53086984 bytes) -- VERIFIED fail-closed\n' % FIRMWARE_SHA).encode())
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
