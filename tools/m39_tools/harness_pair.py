# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 Gate 1: the same no-mod control power-off (M37's m37-p3c-change-control-halt arguments, --control) run twice, once
with the current harness and once with the M37 harness (the sealed still_effects.py, in the isolated copy
.tools/x100t-m37src/src, put first on PYTHONPATH; its adapted/, reports/ and x100vi/ are directory junctions to
the real ones, so file-relative paths resolve as before). Everything else is shared. Emulator only; no camera.

Usage: python reports/m39_tools/harness_pair.py [NAME ...]"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OUT = DEV / 'reports/custom-run'
COPY = DEV.parent / 'x100t-m37src/src'


def arguments():
    a = json.loads((OUT / 'm37-p3c-change-control-halt/run.json').read_text())['arguments']
    return ['--media', a['media'], '--recipe-card', a['recipe_card'], '--drive', a['drive'], '--control', '--native',
            '--halt', '--lamps']


def one(name, harness):
    env = dict(os.environ)
    if harness == 'm37':
        env['PYTHONPATH'] = str(COPY) + os.pathsep + env['PYTHONPATH']
    output = OUT / name
    with open(OUT / (name + '.log'), 'w') as log:
        code = subprocess.run([sys.executable, '-c', 'import x100t_dev.still_effects as s; print("harness", s.__file__, flush=True); s.main()',
                               '--output', str(output), *arguments()], stdout=log, stderr=subprocess.STDOUT, env=env, cwd=DEV).returncode
    return name, code


JOBS = {'m39-pair-m37-harness': 'm37', 'm39-pair-current-harness': 'current'}


def main():
    names = sys.argv[1:] or list(JOBS)
    with ThreadPoolExecutor(2) as pool:
        for name, code in pool.map(lambda name: one(name, JOBS[name]), names):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
