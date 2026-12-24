# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 install plans (copied from M86's plans.py), recorded with M63's unchanged recorder. Every configuration is M86's
default (Thumb-2 on the four cold files, playback, framing, icons, photo record) plus the switches CONFIGS names.
'm86' is that default itself and must reproduce plan-m86-m86 byte for byte.

    python reports/m87_tools/plans.py [CONFIG ...] [--workers N]     (outputs reports/m87-prov/plan-m87-*)"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)

FOUR = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB', 'X100T_FRAMING',
         'X100T_OZ_COLD', 'X100T_PLAYBACK_ICONS', 'X100T_PHOTO_RECORD', 'X100T_CUSTOM_BKT', 'X100T_PHONE_COPY',
         'X100T_FAVORITE_GUARD', 'X100T_SLOT_NAMES', 'X100T_FILM_ROLL', 'X100T_FRAMING_STYLE', 'X100T_RAW_VIGNETTE')
M87 = CLEAN[6:7] + CLEAN[9:]                    # M87's switches: explicit in every named configuration ('default' leaves all unset)
ON = lambda *names: {**{name: '0' for name in M87}, **{f'X100T_{name}': '1' for name in names}}
CONFIGS = {'default': None, 'm86': ON(), 'oz': ON('OZ_COLD'), 'raw': ON('RAW_VIGNETTE'), 'core': ON('PHONE_COPY', 'FAVORITE_GUARD', 'RAW_VIGNETTE'), 'core-oz': ON('PHONE_COPY', 'FAVORITE_GUARD', 'RAW_VIGNETTE', 'OZ_COLD'),
           'photo': ON('PHONE_COPY', 'FAVORITE_GUARD', 'RAW_VIGNETTE', 'CUSTOM_BKT', 'SLOT_NAMES'),
           'photo-oz': ON('PHONE_COPY', 'FAVORITE_GUARD', 'RAW_VIGNETTE', 'CUSTOM_BKT', 'SLOT_NAMES', 'OZ_COLD'), 'phone': ON('PHONE_COPY'), 'bkt': ON('CUSTOM_BKT'), 'guard': ON('FAVORITE_GUARD'), 'names': ON('SLOT_NAMES'),
           'roll': ON('FILM_ROLL'), 'style': ON('FRAMING_STYLE'),
           'all': ON('PHONE_COPY', 'CUSTOM_BKT', 'FAVORITE_GUARD', 'SLOT_NAMES', 'FILM_ROLL', 'FRAMING_STYLE', 'RAW_VIGNETTE'),
           'all-oz': ON('PHONE_COPY', 'CUSTOM_BKT', 'FAVORITE_GUARD', 'SLOT_NAMES', 'FILM_ROLL', 'FRAMING_STYLE', 'RAW_VIGNETTE', 'OZ_COLD')}


def record(name):
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    if CONFIGS[name] is not None:
        env.update(dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', X100T_FRAMING='1', X100T_PLAYBACK_ICONS='1', X100T_PHOTO_RECORD='1'), **CONFIGS[name])
    out = PROV / f'plan-m87-{name}'
    log = PROV / f'plan-m87-{name}.log'
    if out.exists():                                # an earlier build of this configuration is kept, numbered
        n = next(i for i in range(1, 1000) if not (PROV / f'plan-m87-{name}.{i}').exists())
        out.rename(PROV / f'plan-m87-{name}.{n}')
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
