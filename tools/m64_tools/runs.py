# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit),
--native. Emulator only; no camera.

Stages:
  mono-page   CREATIVE EFFECTS > MONOCHROMATIC COLOR by native keys, no shot: the page, both rows' lists (screenshots)
  mono-extents the +6..+9 and -6..-9 value labels drawn unshifted, measured into fx_value_extents.json
  mono        MONOCHROMATIC COLOR on captured photographs (X100T_M64_MONOCHROMATIC_COLOR.md; mono_jobs.py)
  mono-b      the cold boot of mono's kept card
  wb          WB SHIFT across stock, added and card films from recipes (wb_jobs.py)
  update      UPDATE RECIPE: update, favorite, CANCEL, BACK, no card, write-protected card (update_jobs.py)
  update-b    the cold boot of update's kept card
  acros-final m64-m-acros-off and -tone again on the final build (with UPDATE RECIPE), as -final, to compare
Usage: python reports/m64_tools/runs.py STAGE [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, RUNS, QUALITY, keys  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW_NO_LIBRARY, MONO_PAGE, OK, OUT, borders, mono_color, negative,  # noqa: E402
                                  save, select, stamp, tab, text)

PEEK = ('--peek', DEV / 'reports/m64_tools/peek.json')
# The final build (with UPDATE RECIPE) moved x100t_fx_mono to 0x5dd674 and mono_table to 0x5e9c68 (llvm-nm of fx.bin
# sha 47831fdd, 302,700 bytes); mono-b and acros-final peek them there.
FINAL = DEV / 'reports/m64_tools/peek-mono-final.json'


def final_peek(job):
    name, arguments = job
    arguments = list(arguments)
    arguments[arguments.index('--peek') + 1] = FINAL
    return name, tuple(arguments)
CLOCK = 846_234_000   # 2026-10-25 09:00:00, as M57's and M58's base clock


def run(job):
    name, arguments = job
    output = RUNS / name
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    env = dict(os.environ, X100T_CLOCK_SECONDS_2000=str(CLOCK))
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)


def page_drive():
    """The page, then each row's list opened at -9 and walked to +9 (the screen shown at each end), then out."""
    drive = tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', f'ROW{MONO_PAGE}', OK, 'SHOW']
    for row in (0, 1):
        drive += [f'ROW{row}', OK, 'SHOW'] + ['DOWN'] * 9 + ['SHOW'] + ['DOWN'] * 9 + ['SHOW', BACK, 'SHOW']
    return drive + [BACK, 'SHOW', BACK, 'EXIT']


def jobs(stage):
    if stage == 'mono-page':
        return [('m64-m-page', (*CHART, '--shots', 0, '--drive', text(page_drive()))),
                ('m64-m-page-set', (*CHART, '--shots', 0, '--drive',
                                    text(mono_color(5, -3) + tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, f'ROW{MONO_PAGE}', OK, 'SHOW', BACK, BACK, 'EXIT'])))]
    if stage == 'mono-extents':
        # The unmeasured value labels (+6..+9, -6..-9) drawn unshifted on the page, for fx_value_extents.json.
        return [(f'm64-m-extent{n}', (*CHART, '--shots', 0, '--drive', text(mono_color(n, -n) + tab(5, CREATIVE_ROW_NO_LIBRARY) +
                                                                        [OK, f'ROW{MONO_PAGE}', OK, 'SHOW', BACK, BACK, 'EXIT'])))
                for n in (6, 7, 8, 9)]
    if stage == 'mono':
        from m64_tools import mono_jobs
        return mono_jobs.jobs()
    if stage == 'mono-b':
        from m64_tools import mono_jobs
        return [final_peek(job) for job in mono_jobs.jobs_b()]
    if stage == 'wb':
        from m64_tools import wb_jobs
        return wb_jobs.jobs(PEEK)
    if stage == 'acros-final':
        from m64_tools import mono_jobs
        return [final_peek((f'{name}-final', arguments)) for name, arguments in mono_jobs.jobs() if name in ('m64-m-acros-off', 'm64-m-acros-tone')]
    if stage in ('update', 'update-b'):
        from m64_tools import update_jobs
        return update_jobs.jobs() if stage == 'update' else update_jobs.jobs_b()
    raise SystemExit(f'unknown stage {stage}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
