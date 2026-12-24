# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 (X100T_M85_FRAMING.md; copied from M84's plans.py): the install plan of the opt-in framing build over the proposed
default (Thumb-2 for the four management files, playback hooks on, X100T_FRAMING=1: the composer hook at 0x13117a0)
with M63's unchanged recorder (reports/m63_tools/install_plan.py), for the experimental runtime's finder runs.

  framing   plan-m85-framing

    python reports/m85_tools/plans.py [CONFIG ...] [--workers N]     (outputs reports/m85-prov/plan-m85-*)"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402  (installs the write guard)

FOUR = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB', 'X100T_FRAMING')
CONFIGS = {'framing': (FOUR, True)}


def record(name):
    thumb, playback = CONFIGS[name]
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    env['X100T_THUMB'] = thumb or 'ARM'          # explicit since the M84 default switch
    env['X100T_PLAYBACK'] = '1' if playback else '0'
    env['X100T_FRAMING'] = '1'
    out = PROV / f'plan-m85-{name}'
    log = PROV / f'plan-m85-{name}.log'
    with open(log, 'w') as stream:
        code = subprocess.run([sys.executable, '-m', 'x100t_dev.launch', '--log', str(DEV / 'reports/launch-log'), '--',
                               str(DEV / 'reports/m63_tools/install_plan.py'), str(out)], cwd=DEV, env=env,
                              stdout=stream, stderr=subprocess.STDOUT).returncode
    return name, code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('configs', nargs='*', default=list(CONFIGS))
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(record, args.configs):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
