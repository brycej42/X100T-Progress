# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit),
--native. Emulator only; no camera.

Stages:
  lifecycle   the cold boot of M57's saved migrated card (m57-m-m56-save), that card with both FXSETS damaged, and a
              second change saved on it (lifecycle-b: that card booted cold and saved again)
  jpeg-trace  read-only call records of stock's JPEG table preparation (0x1cb54c0), quantizer scaling (0x10c205c) and
              retry decision (0x1cb55e4) at FINE, NORMAL and FINE+RAW, on the chart and on a high-entropy scene
  negative    NEGATIVE (CREATIVE EFFECTS > NEGATIVE by native keys): OFF against M57's m57-n-off, the page, nine sizes,
              five frames, the stamp over it, RAW+JPEG at L 3:2 and S 1:1, color and monochrome films, every effect, a
              recipe, C1, RESET and a kept card (negative-b: its cold boot)
  ultra       ULTRAFINE core (drive key ULTRA1, before the native IMAGE QUALITY choices): FINE, FINE+RAW and NORMAL
              references with ULTRA on the chart, a high-entropy scene, the film scene and every effect, with the calls
Usage: python reports/m58_tools/runs.py STAGE [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, RUNS  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW_NO_LIBRARY, OK, OUT, borders, negative, save, select, stamp, tab,  # noqa: E402
                                  text)
from m47_tools.runs import QUALITY, keys  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m56_tools.runs import reset  # noqa: E402

PEEK = ('--peek', DEV / 'reports/m58_tools/peek.json')
CLOCK = 846_234_000   # 2026-10-25 09:00:00, as M57's base clock
# Stock JPEG routines (X100T 1.11, overlay arena; X100T_M58_JPEG_QUALITY.md).
PREPARE, SCALE, SUBMIT, RETRY = 0x1cb54c0, 0x10c205c, 0x1cb553c, 0x1cb55e4
TRACE = 'CALLS:%x,%x,%x,%x' % (PREPARE, SCALE, SUBMIT, RETRY)
# SHOOTING 1 IMAGE QUALITY picker, from FINE: FINE, NORMAL, FINE+RAW, NORMAL+RAW, RAW (m47_tools QUALITY = FINE+RAW).
QUALITY_ROW = ['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M']


def quality(steps):
    return QUALITY_ROW + ['DOWN'] * steps + ['EXE_M', 'EXIT']


def run(job):
    name, arguments = job
    output = RUNS / name
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    env = dict(os.environ, X100T_CLOCK_SECONDS_2000=str(CLOCK))
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def jobs(stage):
    if stage == 'lifecycle':
        from m58_tools import cards
        prepared = cards.prepare()
        return [('m58-l-migrated-b', ('--media', RUNS / 'm57-m-m56-save', '--chart', *PEEK, '--drive', 'WAIT2')),
                ('m58-l-fxsets-both', ('--media', prepared['fxsets-both'], '--chart', *PEEK, '--drive', 'WAIT2')),
                # A second cycle on the migrated card: a change (CORNER BOTTOM LEFT), saved after stock power-off ...
                ('m58-l-migrated-change', ('--media', RUNS / 'm57-m-m56-save', '--chart', *PEEK, '--save-media',
                                           '--drive', text(stamp(1, 1, 0, 1))))]
    if stage == 'lifecycle-b':
        # ... then that card booted cold and saved again with no change.
        return [('m58-l-migrated-cold', ('--media', RUNS / 'm58-l-migrated-change', '--chart', *PEEK, '--save-media', '--drive', 'WAIT2'))]
    if stage == 'jpeg-trace':
        out = []
        for label, steps in (('fine', 0), ('normal', 1), ('fineraw', 2)):
            big = ('--big-card',) if steps == 2 else ()
            out.append((f'm58-j-{label}-chart', ('--media', OUT / 'build7', '--chart', *big, *PEEK,
                                                  '--drive', text(quality(steps) + [TRACE]))))
            out.append((f'm58-j-{label}-noise', ('--media', OUT / 'build7', '--texture', 40, *big, *PEEK,
                                                  '--drive', text(quality(steps) + [TRACE]))))
        return out
    if stage == 'negative':
        return negative_jobs()
    if stage == 'negative-b':
        return [('m58-n-keep-b', ('--media', RUNS / 'm58-n-keep', '--chart', *PEEK, '--drive', 'WAIT2'))]
    if stage == 'ultra':
        return ultra_jobs()
    if stage == 'quality-native':
        return quality_native_jobs()
    if stage == 'quality-native-b':
        return [('m58-q-keep-b', ('--media', RUNS / 'm58-q-keep', '--chart', *PEEK, '--drive',
                                  text(QUALITY_ROW + ['SHOW', 'EXIT', TRACE])))]
    if stage == 'quality-trace':
        # Read only: stock's setting write (0x8a9bb8), apply (0x10810bc) and child-key translation (0x108e2b0) while
        # IMAGE QUALITY goes FINE -> NORMAL -> FINE+RAW -> FINE, with the picker shown.
        points = 'CALLS:%x,%x,%x' % (0x8a9bb8, 0x10810bc, 0x108e2b0)
        drive = ([points] + QUALITY_ROW + ['SHOW', 'DOWN', 'EXE_M', 'EXIT'] + QUALITY_ROW + ['SHOW', 'DOWN', 'EXE_M', 'EXIT'] +
                 QUALITY_ROW + ['SHOW', 'UP', 'UP', 'EXE_M', 'EXIT', 'CALLS_STOP'])
        return [('m58-q-trace', ('--media', OUT / 'build7', '--chart', '--shots', 0, *PEEK, '--drive', text(drive)))]
    raise SystemExit(f'unknown stage {stage}')


CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)
EVERY = (2, 1, 4, 2, 2, 2, 2, 7, 2, 2, 1)       # M56's every-effect values (grain to leaks)
CARDS = DEV / 'reports/m58-prov/cards'


def neg(base, k=0, film=0, values=None, frame=None, stamped=False, before=(), on=1):
    drive = list(before) + (keys(values, k=k, film=film).split() if values else keys(k=k, film=film).split())
    if frame is not None:
        drive += borders(1, frame)
    drive += negative(on)
    if stamped:
        drive += stamp(1)
    return (*base, '--drive', text(drive))


def recipe_card():
    import json
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'negative.json'
    if not path.exists():
        body = dict(v=1, name='Negative Provia', film_simulation='Provia', negative='on')
        bad = dict(v=1, name='Bad Negative', film_simulation='Provia', negative='yes')
        spec = {'FUJIMOD/RECIPES/A_NEG.JSN': json.dumps(body, indent=1) + chr(10),
                'FUJIMOD/RECIPES/B_BAD.JSN': json.dumps(bad, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def negative_jobs():
    page = tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', 'ROW1', OK, 'SHOW', BACK, 'SHOW', BACK, 'EXIT']
    out = [('m58-n-off', (*CHART, '--drive', keys())),                       # = m57-n-off, byte for byte
           ('m58-n-off-stamp', (*CHART, '--drive', text(keys().split() + stamp(1)))),   # = m57-n-format0
           ('m58-n-page', (*CHART, '--shots', 0, '--drive', text(page + negative(1) + page))),
           ('m58-n-on', neg(CHART)),
           # ON then OFF, after the stock keys (a menu change first leaves the menu on SHOOTING 6, where the film-row
           # search fails: attempts/on-off-order): M57's output again
           ('m58-n-on-off', (*CHART, '--drive', text(keys().split() + negative(1) + negative(0))))]
    out += [(f'm58-n-size{k}', neg(CHART, k=k)) for k in range(1, 9)]
    out += [(f'm58-n-border{b}', neg(CHART, frame=b)) for b in range(5)]
    out += [('m58-n-border0-stamp', neg(CHART, frame=0, stamped=True)), ('m58-n-border4-s11-stamp', neg(CHART, k=8, frame=4, stamped=True)),
            ('m58-n-raw-l32', neg(CHART, before=QUALITY)), ('m58-n-raw-s11', neg(CHART, k=8, frame=4, before=QUALITY)),
            ('m58-n-scene-provia', neg(SCENE)), ('m58-n-scene-acros', neg(SCENE, film=20)),
            ('m58-n-scene-every', neg(SCENE, film=14, values=EVERY, frame=4, stamped=True)),
            ('m58-n-scene-every-positive', (*SCENE, '--drive', text(keys(EVERY, film=14).split() + borders(1, 4) + stamp(1)))),
            ('m58-n-recipe', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--drive', text(recipes(0)))),
            ('m58-n-c1', (*CHART, '--drive', text(negative(1) + save(1) + negative(0) + select(1)))),
            ('m58-n-reset', (*CHART, '--drive', text(keys(EVERY).split() + negative(1) + reset('ok')))),
            ('m58-n-keep', (*CHART, '--save-media', '--drive', text(negative(1))))]
    return out


def quality_native_jobs():
    """IMAGE QUALITY's own picker: ULTRAFINE is the sixth choice (5 steps down from FINE), ULTRAFINE+RAW the seventh."""
    page = QUALITY_ROW + ['SHOW', 'DOWN', 'DOWN', 'DOWN', 'DOWN', 'DOWN', 'SHOW', 'DOWN', 'SHOW', 'EXE_M', 'SHOW', 'EXIT', 'OPEN', 'SHOW', 'EXIT']
    return [('m58-q-page', (*CHART, '--shots', 0, '--drive', text(page + QUALITY_ROW + ['SHOW', 'EXIT']))),
            ('m58-q-ultra-chart', (*CHART, '--drive', text(quality(5) + [TRACE]))),
            ('m58-q-ultra-noise', ('--media', OUT / 'build7', '--texture', 40, *PEEK, '--drive', text(quality(5) + [TRACE]))),
            ('m58-q-ultraraw-chart', ('--media', OUT / 'build7', '--chart', '--big-card', *PEEK, '--drive', text(quality(6) + [TRACE]))),
            # ULTRAFINE, then NORMAL from the same picker (four up from ULTRAFINE): stock NORMAL, the mode cleared
            ('m58-q-ultra-normal', (*CHART, '--drive', text(quality(5) + QUALITY_ROW + ['UP'] * 4 + ['EXE_M', 'EXIT', TRACE]))),
            # ULTRAFINE, then C1 recalled: the custom setting does not change the global choice
            ('m58-q-ultra-c1', (*CHART, '--drive', text(quality(5) + select(1) + [TRACE]))),
            ('m58-q-keep', (*CHART, '--save-media', '--drive', text(quality(5))))]


def ultra_jobs():
    out = []
    scenes = (('chart', ('--chart',)), ('noise', ('--texture', 40)), ('scene', ('--film-scene', 0.67)))
    for label, scene in scenes:
        for quality_label, steps, ultra in (('fine', 0, 0), ('normal', 1, 0), ('ultra', 0, 1)):
            if label != 'scene' and not ultra:
                continue                  # FINE and NORMAL on chart and noise are m58-j-fine-*, m58-j-normal-*
            out.append((f'm58-u-{quality_label}-{label}', ('--media', OUT / 'build7', *scene, *PEEK, '--drive',
                                                            text(quality(steps) + [f'ULTRA{ultra}', TRACE]))))
        out.append((f'm58-u-ultraraw-{label}', ('--media', OUT / 'build7', *scene, '--big-card', *PEEK, '--drive',
                                                 text(quality(2) + ['ULTRA1', TRACE]))))
    out += [('m58-u-off-chart', ('--media', OUT / 'build7', '--chart', *PEEK, '--drive', text(quality(0) + ['ULTRA0', TRACE]))),
            ('m58-u-fine-every', ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK, '--drive', text(quality(0) + keys(EVERY, film=14).split() + borders(1, 4) + ['ULTRA0', TRACE]))),
            ('m58-u-ultra-every', ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK, '--drive', text(quality(0) + keys(EVERY, film=14).split() + borders(1, 4) + ['ULTRA1', TRACE])))]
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
