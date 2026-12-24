# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track 3.1 (X100T_M82_STOCK_RAW_BEHAVIOR.md): stock RAW CONVERSION geometry on unmodified firmware 1.11.

    python reports/m82_tools/stock_raw.py shots [--workers N]
        FINE+RAW captures with no patches at all (--native --control: stock firmware, native keys) at
        L 3:2, L 16:9, L 1:1, M 3:2, M 16:9, M 1:1 and S 3:2 (runs m82-sr-*)
    python reports/m82_tools/stock_raw.py convert
        writes experimental stage A jobs (experimental build 4, nothing installed) into m60/qual80: each capture's JPEG and
        RAF on the card, then playback > RAW CONVERSION developed through REFLECT SHOOTING COND. or through the
        conversion settings screen (Q), with the current IMAGE SIZE left at L 3:2 or first changed to another aspect.
        Stock never writes the mod-region word M81's stage-G steps waited on, so these steps wait by time."""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, RUNS, size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from m80_tools.playback_runs import FINE_RAW  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

SHOTS = ('l32', 'l169', 'l11', 'm32', 'm169', 'm11', 's32')
Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
OK, D, BACK = 'P:menu_ok_button', 'P:selector.down::4', 'P:disp_back_button'
# IMAGE SIZE from REC with a menu opened on SHOOTING 1's first row (M75 size()): row index in the stock L/M/S x 3:2/16:9/1:1 picker
STOCK_SIZES = ['L3:2', 'L16:9', 'L1:1', 'M3:2', 'M16:9', 'M1:1', 'S3:2', 'S16:9', 'S1:1']
# Shot name -> stock picker label. The first shots took their row from M80's ROWS, which index the modded list with the six
# added ratios; on stock the M and S rows wrapped to L (attempt kept in m59-experimental/m82/sr-failed-1).
SHOT_SIZE = dict(l32='L3:2', l169='L16:9', l11='L1:1', m32='M3:2', m169='M16:9', m11='M1:1', s32='S3:2')


def set_size(label):
    return [OK, 'R:50', D, D, OK, 'R:50'] + [D] * STOCK_SIZES.index(label) + [OK, 'R:50', BACK, 'R:50', BACK, 'R:50']


# playback > MENU/OK (playback menu opens on RAW CONVERSION when the frame has a RAF) > MENU/OK (conversion screen)
OPEN = ['R:100', 'P:playback_button', 'R:150', OK, 'R:80', OK, 'R:200']
# The manual: choose settings, Q previews the JPEG, MENU/OK stores it. The preview is up within 64 M instructions; the
# camera's own AUTO POWER OFF (2 MIN default, not changed by these jobs) ends a long wait, so the steps wait briefly.
REFLECT = [OK, 'R:200', 'P:quick_menu_button::4', 'R:300', OK, 'UNTILJPG:2:900']   # MENU/OK on REFLECT SHOOTING COND. first
SETTINGS = ['P:quick_menu_button::4', 'R:300', OK, 'UNTILJPG:2:900']               # Q on the conversion screen (M81 path)


def convert_jobs():
    jobs = []
    for n in SHOTS:
        jobs.append((f'm82-src-q-{n}', [], SETTINGS, n))
        jobs.append((f'm82-src-r-{n}', [], REFLECT, n))
    for n, label in (('l169', 'S1:1'), ('l32', 'L16:9'), ('l11', 'M16:9')):   # current aspect changed before developing
        jobs.append((f'm82-src-x-{n}', set_size(label), SETTINGS, n))
    return jobs


def write_convert():
    names = []
    for name, before, develop, shot in convert_jobs():
        src = RUNS / f'm82-sr-{shot}'
        (Q / f'{name}-stage.txt').write_text('A\n')
        (Q / f'{name}-build.txt').write_text('4\n')
        (Q / f'{name}-apo.txt').write_text('OFF\n')
        (Q / f'{name}-limit.txt').write_text('3600 900\n')
        (Q / f'{name}-args.txt').write_text(
            f'--sensor-scene <HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual78/scene-m78-c2-resize-32.bmp '
            f'--card-file DCIM/100_FUJI/DSCF0001.JPG={(src / "DSCF0001.JPG").as_posix()} '
            f'--card-file DCIM/100_FUJI/DSCF0001.RAF={(src / "DSCF0001.RAF").as_posix()}\n')
        (Q / f'{name}-steps.txt').write_text(' '.join(['R:100'] + before + OPEN + develop + ['SAVE']) + '\n')
        bmp = Q / 'scene-m81-gconv-A-l169.bmp'
        (Q / f'scene-{name}.bmp').write_bytes(bmp.read_bytes())
        names.append(name)
    (Q / 'm82-src.txt').write_text('\n'.join(names) + '\n')
    print(len(names), 'jobs in', Q / 'm82-src.txt')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--only', nargs='*', default=list(SHOTS))
    args = parser.parse_args()
    if args.stage == 'convert':
        return write_convert()

    def one(name):
        arguments = (*media(), '--chart', '--control', '--drive', text(quality(FINE_RAW) + size(STOCK_SIZES.index(SHOT_SIZE[name]))))
        out = f'm82-sr-{name}'
        command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
                   '--output', str(RUNS / out), '--native', *map(str, arguments)]
        env = {k: v for k, v in os.environ.items() if k not in ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES')}
        with open(RUNS / f'{out}.log', 'w') as log:
            code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
        (RUNS / f'{out}.exit').write_text(f'{code}\n')
        return out, code
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(one, args.only):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
