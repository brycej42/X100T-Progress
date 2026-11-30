# SPDX-License-Identifier: GPL-2.0-or-later
"""M45 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native.
Settings are chosen by native keys before the shot (m44 runs.keys: IMAGE SIZE, the six effect values, then FILM<v>).

Stages:
  seeds   grain STRONG on the chart: no fixed seed (--seed 0) at clock 0 twice and at clock 100000000; the fixed default
          seed twice; two shots in one session; M 16:9; grain OFF with no fixed seed. The clock is the power
          controller's clock input (X100T_CLOCK_SECONDS_2000, two_boot.options).
  raw     RAW+JPEG (FINE+RAW) at L 3:2 and S 1:1, effects OFF and all, on the bounded chart route (chart_route.py).
  route   halation STRONG WARM, Color Chrome + FX Blue STRONG and all effects at L 3:2 on the bounded route, for
          comparison with M44's fixed-address route.
  films   the camera-side reference scene (test_chart.film_scene, scale 0.67), effects OFF: PROVIA, Velvia, ASTIA,
          ETERNA, CLASSIC Neg., ACROS and card film 200 (picker value 24, with the M10 recipe card).
Emulator only; no camera.

Usage: python reports/m45_tools/runs.py STAGE [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from x100t_dev.custom_run import OUT, effects, text  # noqa: E402
from m43_tools.runs import size  # noqa: E402
from m44_tools.runs import ALL, OFF, keys  # noqa: E402

LOG = DEV / 'reports/launch-log'
CHART = ('--media', OUT / 'build7', '--chart')
STRONG = (2, 0, 0, 0, 0, 0)
QUALITY = ['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M', 'DOWN', 'DOWN', 'EXE_M', 'EXIT']
CARD = ('--recipe-card', DEV / 'reports/native-recipes/m10/cap16.json')


def jobs(stage):
    if stage == 'seeds':
        return [('m45-seed0-clock0', (*CHART, '--seed', 0, '--drive', keys(STRONG)), 0),
                ('m45-seed0-clock0-repeat', (*CHART, '--seed', 0, '--drive', keys(STRONG)), 0),
                ('m45-seed0-clock1e8', (*CHART, '--seed', 0, '--drive', keys(STRONG)), 100000000),
                ('m45-fixed-a', (*CHART, '--drive', keys(STRONG)), 0),
                ('m45-fixed-b', (*CHART, '--drive', keys(STRONG)), 100000000),
                ('m45-seed0-two-shots', (*CHART, '--seed', 0, '--shots', 2, '--drive', keys(STRONG)), 0),
                ('m45-seed0-M-16x9', (*CHART, '--seed', 0, '--drive', keys(STRONG, 4)), 0),
                ('m45-seed0-off', (*CHART, '--seed', 0, '--drive', keys(OFF)), 0),
                ('m45-chart-off', (*CHART, '--drive', keys(OFF)), 0)]
    if stage == 'raw':
        out = []
        for k, label in ((0, 'L-3x2'), (8, 'S-1x1')):
            for name, values in (('off', OFF), ('all', ALL)):
                out.append((f'm45-raw-{label}-{name}', (*CHART, '--big-card', '--drive', text(size(k) + QUALITY + effects(values) + ['FILM0'])), 0))
        return out
    if stage == 'route':
        return [('m45-route-halo-strong-warm', (*CHART, '--drive', keys((0, 0, 3, 0, 0, 0))), 0),
                ('m45-route-chrome-both-strong', (*CHART, '--drive', keys((0, 0, 0, 0, 2, 2))), 0),
                ('m45-route-all', (*CHART, '--drive', keys(ALL)), 0)]
    if stage == 'films':
        scene = ('--media', OUT / 'build7', '--film-scene', 0.67)
        out = [(f'm45-film-{name}', (*scene, '--drive', keys(OFF, film=value)), 0)
               for name, value in (('provia', 0), ('velvia', 3), ('astia', 1), ('eterna', 14), ('classic-neg', 15), ('acros', 20))]
        out.append(('m45-film-card24', (*scene, *CARD, '--drive', keys(OFF, film=24)), 0))
        out.append(('m45-film-eterna-cards', (*scene, *CARD, '--drive', keys(OFF, film=14)), 0))
        return out
    raise SystemExit('unknown stage')


def run(job):
    name, arguments, clock = job
    output = OUT / name
    if (output / 'run.json').exists():
        return name, 0
    env = dict(os.environ, X100T_CLOCK_SECONDS_2000=str(clock))
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    with open(OUT / f'{name}.log', 'w') as log:
        return name, subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=env).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('seeds', 'raw', 'route', 'films'))
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
