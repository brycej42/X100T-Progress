# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 (X100T_M86_COMPILER_OPTIMIZATION.md; copied from M85's plans.py): install plans with M63's unchanged recorder
(reports/m63_tools/install_plan.py), for the experimental runtime. Every config is the proposed default's base
(Thumb-2 for the four management files, playback hooks on) plus:

  oz            X100T_OZ_COLD=1 (-Oz on the seven cold non-pixel files)          plan-m86-oz
  oz-framing    X100T_OZ_COLD=1 and X100T_FRAMING=1                               plan-m86-oz-framing
  default       neither (reproduces M84's plan-m84-thumb-pb1)                     plan-m86-default
  default-check default again after M86's last source edit; plan.bin must equal plan-m86-default's
  framing       X100T_FRAMING=1 (reproduces M85's plan-m85-framing)               plan-m86-framing
  photo         X100T_PHOTO_RECORD=1                                              plan-m86-photo
  icons         X100T_PLAYBACK_ICONS=1                                            plan-m86-icons
  bracket       the proposed default and X100T_CUSTOM_BKT=1                       plan-m86-bracket
  unset         no switch set at all: must equal plan-m86-m86                     plan-m86-unset
  m86           framing, icons and photo record: M86's proposed default           plan-m86-m86
  m86-oz        the proposed default with X100T_OZ_COLD=1                         plan-m86-m86-oz

    python reports/m86_tools/plans.py [CONFIG ...] [--workers N]     (outputs reports/m86-prov/plan-m86-*)"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)

FOUR = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB', 'X100T_FRAMING',
         'X100T_OZ_COLD', 'X100T_PLAYBACK_ICONS', 'X100T_PHOTO_RECORD', 'X100T_CUSTOM_BKT')
CONFIGS = {'oz': dict(X100T_OZ_COLD='1'), 'oz-framing': dict(X100T_OZ_COLD='1', X100T_FRAMING='1'),
           'default': {}, 'default-check': {}, 'framing': dict(X100T_FRAMING='1'),
           'icons': dict(X100T_PLAYBACK_ICONS='1'),
           'photo': dict(X100T_PHOTO_RECORD='1'),
           'bracket': dict(X100T_FRAMING='1', X100T_PLAYBACK_ICONS='1', X100T_PHOTO_RECORD='1', X100T_CUSTOM_BKT='1'),
           'unset': None,
           'm86': dict(X100T_FRAMING='1', X100T_PLAYBACK_ICONS='1', X100T_PHOTO_RECORD='1'),
           'm86-oz': dict(X100T_FRAMING='1', X100T_PLAYBACK_ICONS='1', X100T_PHOTO_RECORD='1', X100T_OZ_COLD='1')}


def record(name):
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    if CONFIGS[name] is not None:
        env.update(dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', X100T_FRAMING='0', X100T_PLAYBACK_ICONS='0', X100T_PHOTO_RECORD='0'), **CONFIGS[name])
    out = PROV / f'plan-m86-{name}'
    log = PROV / f'plan-m86-{name}.log'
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
