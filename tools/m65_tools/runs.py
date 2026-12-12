# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 run plan. Full emulated boots of build7 through x100t_dev.launch (approved emulator plus code_buffer_commit),
--native. Emulator only; no camera.

Stages:
  avail      MONOCHROMATIC COLOR availability by film (X100T_M65_MONOCHROMATIC_AVAILABILITY.md; checked by avail_check.py)
  diag       the development-only capacity build (X100T_FX_DEFINES=X100T_DIAGNOSTIC_CAPACITY, its own work directory):
             five more pages on the spare groups, settings past 0x40f, 21 row icons (X100T_M65_NATIVE_MENU_ARCHITECTURE.md)
  diag-b     the cold boot of diag's kept card, on the same diagnostic build
Usage: python reports/m65_tools/runs.py STAGE [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, RUNS, keys  # noqa: E402
from x100t_dev.custom_run import BACK, CREATIVE_ROW_NO_LIBRARY, OK, OUT, mono_color, tab, text  # noqa: E402

CLOCK = 846_234_000   # 2026-10-25 09:00:00, as M57's and M58's base clock
PEEK = ('--peek', DEV / 'reports/m65_tools/peek.json')
CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
DIAGNOSTIC = dict(X100T_FX_DEFINES='X100T_DIAGNOSTIC_CAPACITY', X100T_FX_WORK='fx-m65-diagnostic')
EFFECTS_TAB = 5


def run(job):
    name, arguments, extra = job
    output = RUNS / name
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    env = dict(os.environ, X100T_CLOCK_SECONDS_2000=str(CLOCK), **extra)
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def creative(row=CREATIVE_ROW_NO_LIBRARY):
    return tab(EFFECTS_TAB, row) + [OK]


def probe():
    """CREATIVE EFFECTS: from DATE STAMP (row 2), two DOWNs, the cursor read after each. With MONOCHROMATIC COLOR
    available the cursor goes 2, 3, 0; dimmed, stock skips it: 2, 0, 1. The screen is captured on DATE STAMP's row."""
    return creative() + ['ROW2', 'SHOW', 'CURSOR', 'DOWN', 'CURSOR', 'SHOW', 'DOWN', 'CURSOR', BACK, 'EXIT']


def films(sequence):
    drive = []
    for film in sequence:
        drive += [f'FILM{film}', 'STATE'] + probe()
    return drive


def jobs(stage):
    if stage == 'avail':
        # a: PROVIA (dimmed), ACROS (available; values set +5 -3), PROVIA (dimmed, values kept), SEPIA (dimmed),
        #    MONOCHROME (available), then a shot on MONOCHROME: the kept values tone it.
        a = keys(film=0).split() + probe() + films([20]) + mono_color(5, -3) + films([0, 5, 7])
        # b: every other monochrome film available, every other color film dimmed, hidden Neutral not in the picker.
        b = keys(film=21).split() + probe() + films([22, 23, 8, 9, 10, 3, 1, 13, 12, 11, 14, 15, 16, 17, 18])
        return [('m65-c-avail-a', (*CHART, '--shots', 1, '--drive', text(a)), {}),
                ('m65-c-avail-b', (*CHART, '--shots', 0, '--drive', text(b)), {})]
    if stage == 'diag':
        # The chain CREATIVE EFFECTS > DIAGNOSTIC 1 > ... > DIAGNOSTIC 5 > NEGATIVE (setting 0x43f) by native keys, each
        # page shown; NEGATIVE set ON; BACK to each parent; then MONOCHROMATIC COLOR (0x45e-0x45f) on ACROS, a shot,
        # MENU/OK re-entry of every page, and the kept card for diag-b.
        chain = creative() + ['ROW1', 'SHOW', OK, 'SHOW']
        for level in range(2, 6):
            chain += ['ROW0', OK, 'SHOW']
        chain += ['ROW0', OK, 'SHOW', 'ROW1', OK, 'SHOW'] + [BACK, 'SHOW'] * 6 + ['EXIT']
        again = creative() + ['ROW1', OK] + ['ROW0', OK] * 4 + ['ROW0', 'SHOW', BACK] + [BACK] * 5 + ['EXIT']
        drive = keys(film=20).split() + chain + mono_color(5, -3) + again + ['STATE']
        return [('m65-a-diag', (*CHART, '--shots', 1, '--drive', text(drive), '--save-media'), DIAGNOSTIC)]
    if stage == 'diag-b':
        # cold boot of the kept card: NEGATIVE ON and MONOCHROMATIC COLOR +5 -3 load; the chain is shown again, and a shot.
        drive = creative() + ['ROW1', OK] + ['ROW0', OK] * 4 + ['ROW0', 'SHOW'] + [BACK] * 6 + ['EXIT', 'STATE']
        return [('m65-a-diag-b', ('--media', RUNS / 'm65-a-diag', '--chart', *PEEK, '--shots', 1, '--drive', text(drive)), DIAGNOSTIC)]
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
