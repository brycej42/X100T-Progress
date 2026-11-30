# SPDX-License-Identifier: GPL-2.0-or-later
"""M47 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native.
Settings are chosen by native keys through the FILM EFFECTS pages (custom_run.effects: all seven values every run).
Stages:
  ui       the HALATION EFFECT page, its STRENGTH and SIZE lists, ULTRA and REALISTIC chosen (label measurement)
  size     the bounded chart route (chart_route.py), L 3:2: OFF; halation STRONG WARM at REALISTIC, MEDIUM, LARGE;
           ULTRA WARM REALISTIC and LARGE; STRONG NEUTRAL LARGE; STRONG RED LARGE
  sizes    halation STRONG WARM LARGE at all nine IMAGE SIZEs; RAW+JPEG (FINE+RAW) at L 3:2 and S 1:1, OFF and LARGE
  clarity  the CLARITY list (label measurement); the chart at clarity 0, +2, +5, -3, -5; every effect together
  clarity-sizes  clarity +3 at all nine IMAGE SIZEs; RAW+JPEG at L 3:2 and S 1:1 (OFF from the sizes stage)
  final    every page with all values; persistence (final-b: the cold boot); C3 with clarity; host-editor recipes
  recall   C1-C7 saved with distinct films and effects (incl. SIZE and ULTRA), then each recalled with a shot;
           persist (save card, power off) and a cold boot; stock SETUP RESET with effects set
Emulator only; no camera.
Usage: python reports/m47_tools/runs.py STAGE [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src')]
from x100t_dev.custom_run import BACK, OK, OUT, effects, save, select, text  # noqa: E402

LOG = DEV / 'reports/launch-log'
RUNS = DEV / 'reports/custom-run'
CHART = ('--media', OUT / 'build7', '--chart')
OFF = (0, 0, 0, 0, 0, 0, 0)
QUALITY = ['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M', 'DOWN', 'DOWN', 'EXE_M', 'EXIT']


def size(k):
    """IMAGE SIZE: SHOOTING 1, FILMROW then UP x3; picker order L/M/S x 3:2/16:9/1:1 (M43)."""
    return ['OPEN', 'FILMROW', 'UP', 'UP', 'UP', 'EXE_M'] + ['DOWN'] * k + ['EXE_M', 'EXIT']


def keys(values=OFF, k=0, film=0, before=()):
    """IMAGE SIZE, then any stock settings (from SHOOTING 1), then the effects, then the film."""
    return text(size(k) + list(before) + effects(values) + [f'FILM{film}'])


# Final checks: grain WEAK LARGE, halation ULTRA NEUTRAL MEDIUM, Color Chrome OFF, FX Blue WEAK, clarity -2 (stored 7).
FINAL = (1, 1, 4, 2, 0, 1, 1, 7)
HALO = {  # name: (strength, color, size) in stored values (color: 0 WARM, 1 RED, 2 NEUTRAL)
    'strong-warm-realistic': (3, 0, 0), 'strong-warm-medium': (3, 0, 1), 'strong-warm-large': (3, 0, 2),
    'ultra-warm-realistic': (4, 0, 0), 'ultra-warm-large': (4, 0, 2),
    'strong-neutral-large': (3, 2, 2), 'strong-red-large': (3, 1, 2)}


def halo(strength, color, spread):
    return (0, 0, strength, color, 0, 0, spread)


# C1-C7: film value and seven effect values (the last is halation size).
SLOTS = {1: (3, (2, 1, 0, 0, 0, 0, 0)), 2: (20, (0, 0, 4, 1, 0, 0, 2)), 3: (15, (0, 0, 0, 0, 2, 2, 0)),
         4: (14, (1, 0, 2, 0, 1, 0, 1)), 5: (11, OFF), 6: (13, (0, 0, 3, 2, 0, 0, 2)), 7: (1, (1, 1, 1, 0, 0, 1, 1))}


def jobs(stage):
    if stage == 'ui':
        page = ['OPEN', 'LEFT', 'ROW5', 'RIGHT', 'ROW35', OK, 'ROW1', OK, 'SHOW', 'ROW0', OK, 'SHOW', 'ROW4', OK, 'SHOW',
                'ROW2', OK, 'SHOW', 'ROW0', OK, 'SHOW', BACK, 'SHOW', BACK, 'SHOW', 'EXIT']
        return [('m47-ui', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(page)))]
    if stage == 'size':
        out = [('m47-chart-off', (*CHART, '--drive', keys()))]
        out += [(f'm47-halo-{name}', (*CHART, '--drive', keys(halo(*v)))) for name, v in HALO.items()]
        return out
    if stage == 'sizes':
        out = [] if os.environ.get('M47_RAW_ONLY') else [(f'm47-large-size{k}', (*CHART, '--drive', keys(halo(3, 0, 2), k))) for k in range(9)]
        for k, label in ((0, 'L-3x2'), (8, 'S-1x1')):
            for name, values in (('off', OFF), ('large', halo(3, 0, 2))):
                out.append((f'm47-raw-{label}-{name}', (*CHART, '--big-card', '--drive', keys(values, k, before=QUALITY))))
        return out
    if stage == 'clarity':
        page = ['OPEN', 'LEFT', 'ROW5', 'RIGHT', 'ROW35', OK, 'SHOW', 'ROW4', OK, 'SHOW', 'ROW0', OK, 'SHOW',
                'ROW4', OK, 'ROW10', 'SHOW', OK, 'SHOW', BACK, BACK, 'EXIT']
        out = [('m47-clarity-ui', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(page)))]
        # stored clarity: 0 for 0, 1-5 for +1..+5, 6-10 for -1..-5
        out += [(f'm47-clarity-{name}', (*CHART, '--drive', keys((0, 0, 0, 0, 0, 0, 0, stored))))
                for name, stored in (('0', 0), ('plus2', 2), ('plus5', 5), ('minus3', 8), ('minus5', 10))]
        out.append(('m47-all-effects', (*CHART, '--drive', keys((2, 1, 4, 0, 2, 2, 2, 3)))))
        return out
    if stage == 'clarity-sizes':
        plus3 = (0, 0, 0, 0, 0, 0, 0, 3)
        out = [(f'm47-clarity-size{k}', (*CHART, '--drive', keys(plus3, k))) for k in range(9)]
        out += [(f'm47-raw-{label}-clarity', (*CHART, '--big-card', '--drive', keys(plus3, k, before=QUALITY)))
                for k, label in ((0, 'L-3x2'), (8, 'S-1x1'))]
        return out
    if stage == 'final':
        pages = ['OPEN', 'LEFT', 'ROW5', 'RIGHT', 'ROW35', OK, 'SHOW', 'ROW0', OK, 'SHOW', BACK, 'ROW1', OK, 'SHOW', BACK, BACK, 'EXIT']
        card = ('--recipe-card', DEV / 'reports/m47-prov/recipe-card.json')
        out = [('m47-final-ui', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(effects(FINAL) + pages))),
               ('m47-final-persist-a', (*CHART, '--save-media', '--halt', '--drive', text(effects(FINAL) + pages))),
               ('m47-final-slot', (*CHART, '--drive', text(effects(FINAL) + save(3) + effects(OFF) + select(3) + pages)))]
        out += [(f'm47-final-recipe-c{k}', ('--media', OUT / 'build7', *card, '--chart', '--drive',
                                            text(effects(OFF) + select(k) + pages))) for k in (1, 2)]
        return out
    if stage == 'final-b':
        pages = ['OPEN', 'LEFT', 'ROW5', 'RIGHT', 'ROW35', OK, 'SHOW', 'ROW0', OK, 'SHOW', BACK, 'ROW1', OK, 'SHOW', BACK, BACK, 'EXIT']
        return [('m47-final-persist-b', ('--media', RUNS / 'm47-final-persist-a', '--chart', '--drive', text(pages)))]
    if stage == 'recall':
        build = []
        for slot, (film, values) in SLOTS.items():
            build += [f'FILM{film}'] + effects(values) + save(slot)
        out = [('m47-recall-build', ('--media', OUT / 'build7', '--chart', '--shots', 0, '--save-media', '--halt', '--drive',
                                     text(build)))]
        return out
    raise SystemExit('unknown stage ' + stage)


def recall_jobs():
    """After m47-recall-build: each slot recalled from the saved card, then a shot."""
    media = RUNS / 'm47-recall-build'
    out = [(f'm47-recall-c{slot}', ('--media', media, '--chart', '--drive', text(keys(OFF).split() + select(slot) + ['SHOW']))) for slot in SLOTS]
    out.append(('m47-recall-restart', ('--media', media, '--chart', '--shots', 0, '--drive',
                                       'OPEN LEFT ROW5 RIGHT ROW35 EXE_M ROW1 EXE_M SHOW DISP_B DISP_B EXIT')))
    return out


def run(job):
    name, arguments = job
    output = RUNS / name
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ)).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('ui', 'size', 'sizes', 'clarity', 'clarity-sizes', 'final', 'final-b', 'recall', 'recall-shots'))
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    planned = recall_jobs() if args.stage == 'recall-shots' else jobs(args.stage)
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, planned):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
