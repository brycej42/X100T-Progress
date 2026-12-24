# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track B (X100T_M83_NATIVE_PLAYBACK.md): native playback through the approved runner (x100t_dev.launch,
still_effects --native, current sources), every action by native keys, playback hooks on (X100T_PLAYBACK=1; RAF geometry
off). Each job shoots one frame at an IMAGE SIZE row (M80's picker rows), then plays it back.

  resize   RESIZE to the target at list position k (from L: M 0, S 1, 640 2; from M: S 0, 640 1; from S: 640 0) for
           every added ratio and every target M81 did not run (M81: L -> M for all six; 65:24 L -> S, 640; M -> S, 640)
  resize2  the same targets at the list position stock opens on: from L the RESIZE list opens on S, not M (m83-rs-l43-s
           drive-09), so in resize k=1 chose 640 and k=2 wrapped to M; outputs are classified by measured frame, and
           resize2 (m83-rs2-*) runs every target resize did not reach (POSITION)
           (started again after a stop: runs that already have a directory are skipped)
  stock    the same stock 3:2 combinations, as the control (k as in resize, so the names say k, not the target)
  stock2   the stock S 3:2 -> 640 control at POSITION (stock's s32-640 chose S: CANNOT EXECUTE)
  protect  PROTECT on an added-size frame (PLAYBACK MENU row 4), then ERASE FRAME, which a protected frame refuses;
           the same ERASE on an unprotected frame as the control

    python reports/m83_tools/playback_runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV  # noqa: E402  (installs the write guard)
from m83_tools.probe import launch  # noqa: E402

sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from m80_tools.playback_runs import FINE_RAW, ROWS  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

RUNS = DEV / 'reports/custom-run'
ADDED = ('6524', '43', '54', '176', '235', '76')
TARGETS = {'l': ('m', 's', '640'), 'm': ('s', '640'), 's': ('640',)}
CALLS = 'CALLS:0x1d25760,0x1d25764,0x1d257f0'
# The list is always M, S, 640 and opens on S (L, M and S sources alike); from an S source, S itself is "CANNOT EXECUTE"
# (m83-rs-s32-640, drive-14), so 640 is one press down there too. DOWN presses from the opening row:
POSITION = {'l': {'s': 0, '640': 1, 'm': 2}, 'm': {'s': 0, '640': 1}, 's': {'640': 1}}
DONE_BY_RESIZE = {('l', r, t) for r in ('43', '54', '176') for t in ('m', '640')} | {('l', '235', '640')}
DONE_BY_M81 = {('l', r, 'm') for r in ADDED} | {('l', '6524', 's'), ('l', '6524', '640'), ('m', '6524', 's'), ('m', '6524', '640')}


def resize_keys(k):
    return ' '.join(['K_PLAY WAIT3 EXE_M WAIT1 DOWN DOWN DOWN EXE_M WAIT1 SHOW'] + ['DOWN WAIT1'] * k +
                    [f'SHOW {CALLS} EXE_M WAIT2 SHOW EXE_M WAIT6 CALLS_STOP SHOW'])


def job(name, row, between):
    # FINE+RAW as M80 and M81: under FINE alone RAW CONVERSION is greyed and the PLAYBACK MENU opens one row lower
    # (the first M83 batch, kept in m59-experimental/m83/attempts/rs-fine-host, reached PROTECT that way)
    flags = (*media(), '--native', '--chart', '--drive', text(quality(FINE_RAW) + size(row)), '--between', between)
    return (name, flags)


def jobs(stage):
    out = []
    if stage in ('resize', 'stock'):
        for s, targets in TARGETS.items():
            for ratio in (ADDED if stage == 'resize' else ('32',)):
                for k, t in enumerate(targets):
                    if stage == 'resize' and (s, ratio, t) in DONE_BY_M81:
                        continue
                    out.append(job(f'm83-rs-{s}{ratio}-{t}', ROWS[f'{s}{ratio}'], resize_keys(k)))
    elif stage == 'resize2':
        for s, targets in POSITION.items():
            for ratio in ADDED:
                for t, k in targets.items():
                    if (s, ratio, t) in DONE_BY_M81 or (s, ratio, t) in DONE_BY_RESIZE or (RUNS / f'm83-rs2-{s}{ratio}-{t}').exists():
                        continue
                    out.append(job(f'm83-rs2-{s}{ratio}-{t}', ROWS[f'{s}{ratio}'], resize_keys(k)))
    elif stage == 'stock2':                                  # the stock S -> 640 control at its position
        out.append(job('m83-rs2-s32-640', ROWS['s32'], resize_keys(POSITION['s']['640'])))
    elif stage == 'protect':
        # PLAYBACK MENU (cursor on RAW CONVERSION under FINE+RAW): PROTECT is row 4; FRAME; OK toggles the shown frame
        protect = ('K_PLAY WAIT3 EXE_M WAIT1 DOWN DOWN DOWN DOWN SHOW EXE_M WAIT1 SHOW EXE_M WAIT2 SHOW EXE_M WAIT2 SHOW '
                   'DISP_B WAIT1 DISP_B WAIT1 DISP_B WAIT1 SHOW ')
        erase = 'DELETE WAIT1 SHOW EXE_M WAIT1 SHOW EXE_M WAIT3 SHOW'          # ERASE: FRAME, then the confirmation
        out.append(job('m83-pb-protect-l6524', ROWS['l6524'], protect + erase))
        out.append(job('m83-pb-erase-l6524', ROWS['l6524'], 'K_PLAY WAIT3 SHOW ' + erase))   # the unprotected control
    else:
        raise SystemExit('unknown stage ' + stage)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    js = jobs(args.stage)
    if args.list:
        for n, _ in js:
            print(n)
        return
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(lambda j: (j[0], launch(j[0], j[1], {'X100T_PLAYBACK': '1'})), js):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
