# SPDX-License-Identifier: GPL-2.0-or-later
"""M44 run plan: halation, Color Chrome, FX Blue and grain from the native effect rows, on the reference chart
(--chart), each with its matching OFF run. Every setting is chosen by native keys before the shot
(custom_run.effects: ROUGHNESS, SIZE, HALATION STRENGTH, HALATION COLOR, COLOR CHROME EFFECT, FX BLUE, in menu order),
then IMAGE SIZE (m43 runs.size) and FILM0. Full emulated boots of build7 through custom_run.run (x100t_dev.launch,
approved fork, code_buffer_commit), --native. Fixed seed unless named. Emulator only; no camera.

Menu values: ROUGHNESS 0 OFF 1 WEAK 2 STRONG; SIZE 0 SMALL 1 LARGE; HALATION STRENGTH 0 OFF .. 3 STRONG;
HALATION COLOR 0 WARM 1 RED 2 NEUTRAL (fx_menu.GROUPS order); COLOR CHROME / FX BLUE 0 OFF 1 WEAK 2 STRONG.

Usage: python reports/m44_tools/runs.py STAGE [--workers N]   (stages: main, sizes, restart)"""
import argparse
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from x100t_dev.custom_run import OUT, batch, effects, select, text  # noqa: E402
from m43_tools.runs import SIZES, size  # noqa: E402

CHART = ('--media', OUT / 'build7', '--chart')
OFF = (0, 0, 0, 0, 0, 0)
ALL = (2, 0, 3, 0, 2, 2)        # grain STRONG SMALL, halation STRONG WARM, Color Chrome STRONG, FX Blue STRONG


MENU_SCREENS = ('OPEN LEFT ROW4 RIGHT ROW34 SHOW EXE_M SHOW EXE_M SHOW DOWN SHOW DISP_B SHOW DISP_B SHOW '
                'ROW35 SHOW EXE_M SHOW EXE_M SHOW DISP_B DOWN SHOW EXE_M SHOW DISP_B DISP_B SHOW '
                'ROW36 SHOW EXE_M SHOW DISP_B SHOW ROW37 SHOW EXE_M SHOW DISP_B SHOW EXIT')
RESTART_SCREENS = 'OPEN LEFT ROW4 RIGHT ROW34 SHOW ROW35 SHOW ROW36 SHOW ROW37 SHOW EXIT FILM0'


def keys(values=OFF, k=0, film=0, extra=()):
    return text(size(k) + effects(values) + list(extra) + [f'FILM{film}'])


def jobs(stage):
    if stage == 'main':
        out = [('m44-chart-off', (*CHART, '--drive', keys())), ('m44-chart-off-repeat', (*CHART, '--drive', keys()))]
        out += [(f'm44-grain-{n}', (*CHART, '--drive', keys(v))) for n, v in
                (('weak', (1, 0, 0, 0, 0, 0)), ('strong', (2, 0, 0, 0, 0, 0)), ('strong-large', (2, 1, 0, 0, 0, 0)))]
        out += [(f'm44-halo-{n}', (*CHART, '--drive', keys((0, 0, s, c, 0, 0)))) for n, s, c in
                (('weak-warm', 1, 0), ('medium-warm', 2, 0), ('strong-warm', 3, 0), ('strong-red', 3, 1), ('strong-neutral', 3, 2))]
        out += [(f'm44-chrome-{n}', (*CHART, '--drive', keys((0, 0, 0, 0, e, b)))) for n, e, b in
                (('weak', 1, 0), ('strong', 2, 0), ('blue-weak', 0, 1), ('blue-strong', 0, 2), ('both-strong', 2, 2))]
        out += [('m44-all', (*CHART, '--drive', keys(ALL))),
                ('m44-grain-runtime-seed-a', (*CHART, '--seed-mode', 1, '--drive', keys((2, 0, 0, 0, 0, 0)))),
                ('m44-grain-runtime-seed-b', (*CHART, '--seed-mode', 1, '--drive', keys((2, 0, 0, 0, 0, 0)))),
                # C2: ACROS with halation STRONG RED; C3: CLASSIC Neg. with Color Chrome and FX Blue STRONG (custom_run.SLOTS)
                ('m44-recall-c2', (*CHART, '--drive', text(size(0) + effects(OFF) + select(2)))),
                ('m44-recall-c3', (*CHART, '--drive', text(size(0) + effects(OFF) + select(3)))),
                ('m44-restart-set', (*CHART, '--shots', 0, '--save-media', '--halt', '--drive', text(size(0) + effects(ALL)))),
                # RAW+JPEG: IMAGE QUALITY two rows above FILM SIMULATION, FINE+RAW two entries down (custom_run 'raw-jpeg').
                ('m44-raw-off', (*CHART, '--big-card', '--drive', keys(OFF, 8, extra=['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M', 'DOWN', 'DOWN', 'EXE_M', 'EXIT']))),
                ('m44-raw-all', (*CHART, '--big-card', '--drive', keys(ALL, 8, extra=['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M', 'DOWN', 'DOWN', 'EXE_M', 'EXIT']))),
                # Stock-interface evidence: each effect row, its nested page, a choice list, BACK (cancel) and EXIT.
                ('m44-menu-screens', ('--media', OUT / 'build7', '--shots', 0, '--drive', MENU_SCREENS))]
        return out
    if stage == 'sizes':
        out = []
        for k, label in enumerate(SIZES):
            out += [(f'm44-size-{label}-off', (*CHART, '--drive', keys(OFF, k))), (f'm44-size-{label}-all', (*CHART, '--drive', keys(ALL, k)))]
        return out
    if stage == 'raw':
        # The main stage's m44-raw-* runs set IMAGE QUALITY after the effect rows; MENU then reopened on the effects tab
        # and FILMROW gave up (exit 1). Here IMAGE QUALITY follows IMAGE SIZE, while the cursor is beside the film row.
        quality = ['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M', 'DOWN', 'DOWN', 'EXE_M', 'EXIT']
        out = []
        for k, label in ((0, 'L-3x2'), (8, 'S-1x1')):
            for name, values in (('off', OFF), ('all', ALL)):
                out.append((f'm44-raw2-{label}-{name}', (*CHART, '--big-card', '--drive', text(size(k) + quality + effects(values) + ['FILM0']))))
        return out
    if stage == 'shots':
        # Seed behavior within one session: two shots, grain STRONG, in each seed mode (0 fixed + per-shot step, 1 tick).
        return [(f'm44-grain-two-shots-mode{m}', (*CHART, '--shots', 2, '--seed-mode', m, '--drive', keys((2, 0, 0, 0, 0, 0))))
                for m in (0, 1)]
    if stage == 'restart':
        return [('m44-restart-shot', ('--media', OUT / 'm44-restart-set', '--chart', '--drive', RESTART_SCREENS))]
    raise SystemExit('unknown stage')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('main', 'sizes', 'restart', 'raw', 'shots'))
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    batch(jobs(args.stage), args.workers)


if __name__ == '__main__':
    main()
