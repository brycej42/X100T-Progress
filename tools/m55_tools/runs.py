# SPDX-License-Identifier: GPL-2.0-or-later
"""M55 run plan: native LIGHT LEAKS. Full emulated boots of build7 through x100t_dev.launch (approved fork plus
code_buffer_commit), --native. Emulator only; no camera. Native settings are chosen through the FILM EFFECTS > LIGHT LEAKS
page (custom_run.effects with eleven values); 'override' runs use the diagnostic drive key LEAKS<word>.

Stages:
  page-final  the same after the new value edges were recorded (right-aligned values)
  page      the LIGHT LEAKS page: rows, lists, current values (SUBTLE, RAINBOW, ON drawn for their value edges)
  native    native captures on the bounded chart and the camera-side scene; the nine image sizes; RAW+JPEG L 3:2, S 1:1;
            ACROS; ETERNA with every effect; a recipe with light_leaks keys applied; SAVE CURRENT SETTINGS; FILM EFFECTS
            RESET; C1 saved then recalled; media saved (stock power-off) for a cold boot; the PLAYBACK menu tabs
  native-b  the cold boot from m55-n-keep: values kept, shot without choosing
  combos    the 18 LEAKS x COLOR x EXPIRED combinations on the chart through the diagnostic override
Usage: python reports/m55_tools/runs.py STAGE [--workers N]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import QUALITY, keys, run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from x100t_dev.custom_run import BACK, OK, OUT, PAGE_RESET_ROW, save, select, tab, text  # noqa: E402

PEEK = ('--peek', DEV / 'reports/m55_tools/peek.json')
CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)
CARDS = DEV / 'reports/m55-prov/cards'
OFF = (0,) * 11
STRONG_WARM_EXPIRED = (0,) * 8 + (2, 0, 1)
EVERY = (2, 1, 4, 2, 2, 2, 2, 7)


def v(leaks, color, expired, base=(0,) * 8):
    return tuple(base) + (leaks, color, expired)


def recipe_card():
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'leaks.json'
    if not path.exists():
        body = dict(v=1, name='Leaky Provia', film_simulation='Provia', light_leaks='strong', light_leaks_color='warm',
                    light_leaks_expired='on')
        bad = dict(v=1, name='Bad Leak', film_simulation='Velvia', grain_roughness='Strong', light_leaks='blinding')
        spec = {'FUJIMOD/RECIPES/A_LEAK.JSN': json.dumps(body, indent=1) + chr(10),
                'FUJIMOD/RECIPES/B_BAD.JSN': json.dumps(bad, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def reset():
    """FILM EFFECTS RESET: the page's last row, OK, then OK on OK in stock's confirmation."""
    return tab(5, 35) + [OK, f'ROW{PAGE_RESET_ROW}', OK, OK, 'SHOW', 'UP', OK, BACK, 'EXIT']


def jobs(stage):
    if stage == 'page-final':
        # After SUBTLE, RAINBOW and ON were measured (fx_value_extents.json): the same frames, values right-aligned.
        return [(name + '-final', args_) for name, args_ in jobs('page')]
    if stage == 'page':
        page = tab(5, 35) + [OK, 'SHOW', 'ROW5', 'SHOW', OK, 'SHOW'] + [OK, 'SHOW', BACK] + ['ROW1', OK, 'SHOW', BACK] + ['ROW2', OK, 'SHOW', BACK, BACK, 'SHOW', BACK, 'EXIT']
        set_values = keys(v(1, 2, 1)).split()
        again = tab(5, 35) + [OK, 'ROW5', 'SHOW', OK, 'SHOW', BACK, BACK, 'EXIT']
        return [('m55-u-page', (*CHART, '--shots', 0, '--drive', text(page))),
                ('m55-u-values', (*CHART, '--shots', 0, '--drive', text(set_values + again)))]
    if stage == 'native':
        out = [('m55-n-off', (*CHART, '--drive', keys(OFF))),
               ('m55-n-strong-warm', (*CHART, '--drive', keys(v(2, 0, 0)))),
               ('m55-n-subtle-red', (*CHART, '--drive', keys(v(1, 1, 0)))),
               ('m55-n-strong-rainbow-expired', (*CHART, '--drive', keys(v(2, 2, 1)))),
               ('m55-n-expired', (*CHART, '--drive', keys(v(0, 0, 1)))),
               ('m55-n-scene-provia', (*SCENE, '--drive', keys(v(2, 0, 1)))),
               ('m55-n-scene-eterna', (*SCENE, '--drive', keys(v(2, 2, 0), film=14))),
               ('m55-n-scene-acros', (*SCENE, '--drive', keys(v(2, 0, 1), film=20))),
               ('m55-n-scene-every', (*SCENE, '--drive', keys(v(2, 2, 1, EVERY), film=14))),
               ('m55-n-scene-every-off', (*SCENE, '--drive', keys(EVERY, film=14))),
               ('m55-n-raw-l32', (*CHART, '--drive', text(QUALITY + keys(v(2, 0, 1)).split()))),
               ('m55-n-raw-l32-off', (*CHART, '--drive', text(QUALITY + keys(OFF).split()))),
               ('m55-n-raw-s11', (*CHART, '--drive', text(QUALITY + keys(v(2, 0, 1), k=8).split()))),
               ('m55-n-recipe', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK,
                                 '--drive', text(recipes(0)))),
               ('m55-n-manual-provia', (*CHART, '--drive', keys(v(2, 0, 1)))),
               ('m55-n-save', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--save-media',
                               '--drive', text(keys(v(1, 2, 0)).split() + tab(5, 37) + [OK, OK, 'SHOW', 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2']))),
               ('m55-n-reset', (*CHART, '--drive', text(keys(v(2, 2, 1, EVERY)).split() + reset()))),
               ('m55-n-c1', (*CHART, '--drive', text(keys(v(2, 1, 1)).split() + save(1) + keys(OFF).split() + select(1)))),
               ('m55-n-manual-c1', (*CHART, '--drive', keys(v(2, 1, 1)))),
               ('m55-n-keep', (*CHART, '--save-media', '--drive', keys(v(2, 2, 1)))),
               ('m55-n-playback', ('--media', OUT / 'build7', '--shots', 0, '--drive',
                                   text(['PLAYBACK', 'WAIT2', 'OPEN', 'LEFT', 'CURSOR', 'SHOW'] + ['DOWN', 'CURSOR', 'SHOW'] * 5 + ['EXIT', 'PLAYBACK'])))]
        out += [(f'm55-n-size{k}', (*CHART, '--drive', keys(v(2, 0, 0), k=k))) for k in range(1, 9)]
        return out
    if stage == 'native-b':
        return [('m55-n-keep-b', ('--media', OUT / 'm55-n-keep', '--chart', *PEEK, '--drive', 'WAIT2'))]
    if stage == 'combos':
        return [(f'm55-c-{leaks}{color}{expired}', (*CHART, '--drive', text(keys(OFF).split() + [f'LEAKS{leaks | color << 4 | expired << 8:#x}'])))
                for leaks in range(3) for color in range(3) for expired in range(2)]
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
