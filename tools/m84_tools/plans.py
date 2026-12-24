# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 (X100T_M84_PLAYBACK_DEFAULT.md, X100T_M84_THUMB_DEFAULT.md): record the install plan of each configuration of
the matrix with M63's unchanged recorder (reports/m63_tools/install_plan.py: the approved installer's own writes,
replayed later by the experimental loader). Same source, firmware and emulator for all four; only the build switches
differ. RAF geometry stays off.

  A  plan-m84-arm-pb0     ARM, playback hooks off
  B  plan-m84-arm-pb1     ARM, playback hooks on (X100T_PLAYBACK=1)
  C  plan-m84-thumb-pb0   Thumb-2 for the four management files (X100T_THUMB), playback off
  D  plan-m84-thumb-pb1   Thumb-2 four files, playback on

    python reports/m84_tools/plans.py [CONFIG ...] [--workers N]     (outputs reports/m84-prov/plan-m84-*)"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)

FOUR = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB')
CONFIGS = {'arm-pb0': ('', False), 'arm-pb1': ('', True), 'thumb-pb0': (FOUR, False), 'thumb-pb1': (FOUR, True)}


def record(name):
    thumb, playback = CONFIGS[name]
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    env['X100T_THUMB'] = thumb or 'ARM'          # explicit since the M84 default switch
    env['X100T_PLAYBACK'] = '1' if playback else '0'
    out = PROV / f'plan-m84-{name}'
    log = PROV / f'plan-m84-{name}.log'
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
