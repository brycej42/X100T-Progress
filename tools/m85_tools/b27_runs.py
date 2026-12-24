# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 B-27 (X100T_M85_B27_DEVELOPMENT_IDENTITY.md): which development of a FILM SIMULATION BKT press is running, read
passively on the approved runner through scan_run.py with SEQ=1 (every CALLS observation kept in order with its
virtual tick). Proposed default build (Thumb-2 management files, playback hooks on), camera-side scene, the declared
empty face result bracket frames wait for (--face-empty), mod effects off.

Each run watches CPU reads of the three bracket film slots (ui_input_settings 0xca2704 + 0x684/0x688/0x68c, written by
the setters 0x90326c / 0x9032dc / 0x90334c) and records, in order, the calls reaching the still pass's stock entry
0x1cb57a4 (which the mod's begin hook precedes) and the stock film read 0x1a02598, plus any POINTS given, from before
the press until after the files are written.

  distinct        FILM SIMULATION BKT with stock's slots (PROVIA, Velvia, ASTIA), one press
  identical       slots 2 and 3 set to PROVIA (SHOOTING MENU 1 row 6), one press
  single          STILL IMAGE, one press
  singles         STILL IMAGE, three presses
  brackets        FILM SIMULATION BKT, two presses
  alias           distinct, watching the slots through the uncached alias (0x40000000 + address) as well (failed: the
                  watch takes physical spans, which already cover every alias; m85/attempts/b27-alias-unmapped)
  block           distinct, watching the whole input-settings block 0xca2704-0xca3000 (writes and readers by PC)

    python reports/m85_tools/b27_runs.py [--points 0xA,0xB] JOB [JOB ...]   (outputs reports/custom-run/m85-b27-JOB)"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV  # noqa: E402  (installs the write guard)
from m85_tools.probe import launch  # noqa: E402

FOUR = 'x100t_fx_recipes.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_profiles.c'
FLAGS = ['--native', '--media', 'reports/custom-run/build7', '--cache', '2', '--seed', '305441741', '--strength', 'off',
         '--size', 'small', '--film-scene', '1', '--face-empty', '--card-budget', '400000']
SLOTS = 'WATCH:ca2d80:ca2d98'
POINTS = ['1cb57a4', '1a02598']
BKT = 'DRIVE WAIT1 DOWN DOWN DOWN DOWN EXE_M WAIT1'
SINGLE = 'DRIVE WAIT1 EXE_M WAIT1'
# FILM SIMULATION BKT is SHOOTING MENU 1 row 6, one below FILM SIMULATION; its rows are FILM 1 / 2 / 3
IDENTICAL = 'OPEN FILMROW DOWN EXE_M WAIT1 DOWN EXE_M UP EXE_M DOWN EXE_M UP UP EXE_M EXIT WAIT2'


def job(name, points):
    calls = 'CALLS:' + ','.join(POINTS + points)
    setup, shots, after = {'distinct': (BKT, 1, 60), 'identical': (f'{IDENTICAL} {BKT}', 1, 60),
                           'single': (SINGLE, 1, 20), 'singles': (SINGLE, 3, 20), 'brackets': (BKT, 2, 60),
                           'alias': (BKT, 1, 60), 'block': (BKT, 1, 60)}[name]
    slots = SLOTS + (',40ca2d80:40ca2d98' if name == 'alias' else '')
    slots = 'WATCH:ca2704:ca3000' if name == 'block' else slots
    drive = f'WAIT1 {setup} {slots} {calls}'
    between = '|'.join(['WAIT1'] * (shots - 1) + ['CALLS_STOP WATCH_STOP'])
    flags = FLAGS + ['--shots', str(shots), '--after', str(after), '--drive', drive, '--between', between]
    env = dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', SCAN='1', SEQ='1')
    return name, launch('m85-b27-' + name, flags, env)


def main():
    args = sys.argv[1:]
    points = []
    if args and args[0] == '--points':
        points = [p.lower().removeprefix('0x') for p in args[1].split(',')]
        args = args[2:]
    with ThreadPoolExecutor(len(args)) as pool:
        for name, code in pool.map(lambda n: job(n, points), args):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
