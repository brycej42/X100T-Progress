# SPDX-License-Identifier: GPL-2.0-or-later
"""M54 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native.
Emulator only; no camera.

Stages:
  nav     the SET-UP navigation discrepancy (X100T_M54_NATIVE_MENU_RELIABILITY.md): the tab column's cursor byte at every
          tab, going UP (wrapping to SET-UP 3) and DOWN through all nine tabs; then each SET-UP tab opened (RIGHT) and its
          rows shown
  probe   the request's output words (0xa0-0xbc) for L 3:2, L 16:9 and S 1:1, logged in x100t_fx words 112-119
  leaks   LIGHT LEAKS on the chart and the camera-side scene: every setting, fixed seeds, color and monochrome films
Usage: python reports/m54_tools/runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import QUALITY, keys, run  # noqa: E402
from x100t_dev.custom_run import OUT, text  # noqa: E402

OFF = (0,) * 8
PEEK = ('--peek', DEV / 'reports/m54_tools/peek-leaks.json')
CHART = ('--media', OUT / 'build7', '--chart', *PEEK)


def jobs(stage):
    if stage == 'nav':
        column = ['OPEN', 'LEFT', 'CURSOR', 'SHOW'] + ['UP', 'CURSOR', 'SHOW'] * 3 + ['DOWN', 'CURSOR', 'SHOW'] * 12 + ['EXIT']
        out = [('m54-n-column', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(column))),
               ('m54-n-column-stock', ('--media', OUT / 'build7', '--control', '--shots', 0, '--drive', text(column)))]
        for tab in (1, 2, 3):
            # The tab column's cursor reads 0-5 for SHOOTING 1-6 and 9-11 for SET-UP 1-3 (6-8 are PLAYBACK's, absent here).
            pages = ['OPEN', 'LEFT', f'ROW{8 + tab}', 'CURSOR', 'RIGHT', 'CURSOR', 'SHOW'] + ['DOWN', 'SHOW'] * 7 + ['EXIT']
            out.append((f'm54-n-setup{tab}', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(pages))))
        return out
    if stage == 'probe':
        return [(f'm54-p-{name}', (*CHART, '--drive', keys(OFF, k=k))) for name, k in (('l32', 0), ('l169', 1), ('s11', 8))]
    if stage == 'leaks':
        return leak_jobs()
    raise SystemExit('unknown stage ' + stage)


SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)
EVERY = (2, 1, 4, 2, 2, 2, 2, 7)
# The setting word: leaks (0 OFF, 1 SUBTLE, 2 STRONG) | color (0 WARM, 1 RED, 2 RAINBOW) << 4 | expired << 8.
LEAK_SETTINGS = {'off': 0x000, 'subtle-warm': 0x001, 'strong-warm': 0x002, 'strong-red': 0x012, 'strong-rainbow': 0x022,
                 'expired': 0x100, 'strong-warm-expired': 0x102}


def shot(base, word, k=0, film=0, values=OFF, before=()):
    return (*base, '--drive', text(list(before) + keys(values, k=k, film=film).split() + [f'LEAKS{word:#x}']))


def leak_jobs():
    out = [(f'm54-l-{name}', shot(CHART, word)) for name, word in LEAK_SETTINGS.items()]
    out += [('m54-l-scene-provia', shot(SCENE, 0x002)), ('m54-l-scene-provia-off', shot(SCENE, 0)),
            ('m54-l-scene-acros', shot(SCENE, 0x002, film=20)), ('m54-l-scene-acros-off', shot(SCENE, 0, film=20)),
            ('m54-l-scene-acros-expired', shot(SCENE, 0x102, film=20)),
            ('m54-l-scene-eterna-every', shot(SCENE, 0x122, film=14, values=EVERY)),
            ('m54-l-scene-eterna-every-off', shot(SCENE, 0, film=14, values=EVERY)),
            ('m54-l-l169', shot(CHART, 0x002, k=1)), ('m54-l-s11', shot(CHART, 0x002, k=8)),
            ('m54-l-raw', shot(CHART, 0x002, before=QUALITY)), ('m54-l-raw-off', shot(CHART, 0, before=QUALITY)),
            ('m54-l-variation', (*shot(CHART, 0x002)[:-1], shot(CHART, 0x002)[-1], '--shots', 4))]
    return out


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
