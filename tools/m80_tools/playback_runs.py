# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 Track A (X100T_M80_NATIVE_PLAYBACK.md): native playback of the added aspects with the M80 playback hooks,
through the approved emulator and runner (x100t_dev.launch, --native, current sources), every action by native keys.

Each job shoots one FINE+RAW frame at an IMAGE SIZE row (picker rows: L 0-8, M 9-17, S 18-26; 3:2, 16:9, 1:1,
65:24, 4:3, 5:4, 17:6, 2.35:1, 7:6), then plays it back:
  info   PLAYBACK, the frame (SHOW), DISP/BACK (SHOW), the PLAYBACK MENU as it opens (SHOW)
  resize PLAYBACK MENU, three DOWNs to RESIZE, the sizes offered (SHOW), the first size, OK, the result (SHOW); the
         resized JPEG is saved beside the original

Usage: python reports/m80_tools/playback_runs.py STAGE [--workers N]
  calib     info and resize at L 3:2 and L 65:24
  info      info at every added L, M and S size and at the stock 3:2, 16:9, 1:1 L sizes
  resize    resize at every added L and M size and at L 3:2, L 16:9"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run, size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

RATIOS = ['32', '169', '11', '6524', '43', '54', '176', '235', '76']
ROWS = {f'{letter}{ratio}': 9 * li + ri for li, letter in enumerate('lms') for ri, ratio in enumerate(RATIOS)}
FINE_RAW = 2
INFO = 'K_PLAY WAIT3 SHOW DISP_B WAIT1 SHOW EXE_M WAIT1 SHOW'
RESIZE = 'K_PLAY WAIT3 EXE_M WAIT1 SHOW DOWN DOWN DOWN SHOW EXE_M WAIT1 SHOW EXE_M WAIT1 SHOW EXE_M WAIT6 SHOW'


def job(kind, name):
    keys = INFO if kind == 'info' else RESIZE
    return (f'm80-pb-{kind}-{name}', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(ROWS[name])),
                                       '--between', keys))


def jobs(stage):
    if stage == 'calib':
        return [job(k, n) for k in ('info', 'resize') for n in ('l32', 'l6524')]
    if stage == 'info':
        return [job('info', n) for n in ROWS if n[1:] not in ('169', '11', '32') or n[0] == 'l']
    if stage == 'resize':
        return [job('resize', n) for n in ROWS if n[0] in 'lm' and (n[1:] not in ('169', '11', '32') or n in ('l32', 'l169'))]
    raise SystemExit('unknown stage ' + stage)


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
