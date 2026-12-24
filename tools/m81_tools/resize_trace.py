# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track A (X100T_M81_NATIVE_RESIZE.md): native RESIZE traced through the approved emulator and runner, every
action by native keys, with the M80 playback hooks installed (X100T_PLAYBACK=1). Read-only CALLS points record the
stages of the stock RESIZE job (overlay 4b) from the parameter build to the encoder and the file write.

    python reports/m81_tools/resize_trace.py STAGE [--workers N]
      trace    L 3:2 (stock control) and L 65:24 to M, CALLS at the stage points
      fixed    with the M81 encoder-index hook: every added L size and L 3:2 to M (cursor UP), L 3:2 and L 65:24 with
               the cursor left (S) and one DOWN (640), M 65:24 to S; CALLS at the encoder setup and return
      sel      L 3:2 and L 65:24, the size list's cursor moved UP UP, DOWN DOWN (selection map)"""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run, size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from m80_tools.playback_runs import ROWS, FINE_RAW  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

# stage points (stock 1.11, overlay 4b): the RESIZE parameter build 0x1d2586c, its call of the resize engine
# 0x1d25a38, the resize completion 0x1cf57dc, the encode job 0x1d25698 and its steps, the readers after it
POINTS = ['0x1d2586c', '0x1d25a38', '0x1cf57dc', '0x1d25698', '0x1d25760', '0x1d25764', '0x1d25780', '0x1d25784',
          '0x1d257d0', '0x1d257d4', '0x1d257ec', '0x1d257f0', '0x1d0c5f0', '0x1d16838', '0x1d00618']
OK_TO_END = 'EXE_M WAIT2 EXE_M WAIT6 CALLS_STOP SHOW'


def job(name, points=POINTS, cursor='UP ', prefix='m81-rs'):
    keys = ('K_PLAY WAIT3 EXE_M WAIT1 DOWN DOWN DOWN EXE_M WAIT1 ' + cursor +
            'CALLS:' + ','.join(points) + ' ' + OK_TO_END)
    return (f'{prefix}-{name}', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(ROWS[name])),
                                 '--between', keys))


def jobs(stage):
    if stage == 'trace':
        return [job(n) for n in ('l32', 'l6524')]
    short = ['0x1d25760', '0x1d25764', '0x1d257f0']
    if stage == 'fixed':
        return ([job(n, short, 'UP ', 'm81-rsf-m') for n in ('l32', 'l6524', 'l43', 'l54', 'l176', 'l235', 'l76')] +
                [job(n, short, '', 'm81-rsf-0') for n in ('l32', 'l6524')] +
                [job(n, short, 'DOWN ', 'm81-rsf-d') for n in ('l32', 'l6524')] + [job('m6524', short, 'UP ', 'm81-rsf-m')])
    if stage == 'mshow':          # M 65:24: the RESIZE list as it opens (SHOW), then cursor left (S) and one DOWN
        return [(f'm81-rsm-{t}-m6524', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(ROWS['m6524'])),
                 '--between', 'K_PLAY WAIT3 EXE_M WAIT1 DOWN DOWN DOWN SHOW EXE_M WAIT1 SHOW ' + c +
                 'CALLS:' + ','.join(short) + ' EXE_M WAIT2 SHOW EXE_M WAIT6 CALLS_STOP SHOW'))
                for t, c in (('0', ''), ('d', 'DOWN '))]
    if stage == 'crop':           # M81 4.3 CROP: the third row, three command-dial steps in (as M78), OK, OK
        keys = ('K_PLAY WAIT3 EXE_M WAIT1 DOWN DOWN SHOW EXE_M WAIT2 SHOW DIAL1 WAIT1 DIAL1 WAIT1 DIAL1 WAIT1 SHOW '
                'EXE_M WAIT2 SHOW EXE_M WAIT6 SHOW')
        return [(f'm81-crop-{n}', (*media(), '--chart', '--dial', '--drive', text(quality(FINE_RAW) + size(ROWS[n])),
                 '--between', keys)) for n in ('l32', 'l6524', 'l176', 'm6524')]
    if stage == 'sel':
        return [job(n, short, c, f'm81-rss-{t}') for n in ('l32', 'l6524') for t, c in (('uu', 'UP UP '), ('dd', 'DOWN DOWN '))]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    os.environ['X100T_PLAYBACK'] = '1'
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
