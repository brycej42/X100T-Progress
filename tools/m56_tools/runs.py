# SPDX-License-Identifier: GPL-2.0-or-later
"""M56 run plan: native FILM BORDERS. Full emulated boots of build7 through x100t_dev.launch (approved fork plus
code_buffer_commit), --native. Emulator only; no camera. Borders are chosen through SHOOTING MENU 6 > CREATIVE EFFECTS >
FILM BORDERS (custom_run.borders).

Stages:
  page       CREATIVE EFFECTS and FILM BORDERS pages, both lists; a style set and the page reopened (value edges)
  page-final the same after the new value edges are recorded
  native     each style on the chart (L 3:2), the nine sizes with 35MM NEGATIVE, every style at L 16:9 and S 1:1,
             RAW+JPEG L 3:2 and S 1:1, scene with PROVIA, ETERNA, ACROS and a card film, every effect + leaks + border,
             a recipe with film_borders keys, SAVE CURRENT SETTINGS, FILM EFFECTS RESET (OK, CANCEL, BACK), C2-C7 saved
             and recalled, media saved after stock power-off, the menu tabs
  native-b   the cold boot from m56-n-keep
Usage: python reports/m56_tools/runs.py STAGE [--workers N]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import QUALITY, keys, run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m50_tools.runs import films_card  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY, OK, OUT, PAGE_RESET_ROW, borders, save, select,  # noqa: E402
                                  tab, text)

PEEK = ('--peek', DEV / 'reports/m56_tools/peek.json')
CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)
CARDS = DEV / 'reports/m56-prov/cards'
STYLES = ('negative', 'slide', 'instant', 'thin', 'conversion')
EVERY = (2, 1, 4, 2, 2, 2, 2, 7, 2, 2, 1)


def shot(base, on, style, k=0, film=0, before=(), row=CREATIVE_ROW_NO_LIBRARY, values=None):
    drive = list(before) + (keys(values, k=k, film=film).split() if values else keys(k=k, film=film).split()) + borders(on, style, row)
    return (*base, '--drive', text(drive))


def recipe_card():
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'borders.json'
    if not path.exists():
        body = dict(v=1, name='Framed Velvia', film_simulation='Velvia', film_borders='on', film_borders_style='slide')
        bad = dict(v=1, name='Bad Frame', film_simulation='Provia', film_borders='on', film_borders_style='polaroid')
        spec = {'FUJIMOD/RECIPES/A_FRAME.JSN': json.dumps(body, indent=1) + chr(10),
                'FUJIMOD/RECIPES/B_BAD.JSN': json.dumps(bad, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def reset(choice):
    """FILM EFFECTS RESET's confirmation: OK on OK, OK on CANCEL, or BACK."""
    end = {'ok': ['UP', OK], 'cancel': [OK], 'back': [BACK]}[choice]
    return tab(5, 35) + [OK, f'ROW{PAGE_RESET_ROW}', OK, OK, 'SHOW'] + end + ['SHOW', BACK, 'EXIT']


def jobs(stage):
    if stage in ('page', 'page-final'):
        suffix = '' if stage == 'page' else '-final'
        page = tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', OK, 'SHOW', OK, 'SHOW', BACK, 'ROW1', OK, 'SHOW', BACK, BACK, 'SHOW', BACK, 'EXIT']
        out = [(f'm56-u-page{suffix}', (*CHART, '--shots', 0, '--drive', text(['OPEN', 'LEFT', 'ROW5', 'RIGHT', 'ROW35', 'SHOW', 'EXIT'] + page)))]
        for style in range(5):
            look = borders(1, style) + tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, OK, 'SHOW', BACK, BACK, 'EXIT']
            out.append((f'm56-u-style{style}{suffix}', (*CHART, '--shots', 0, '--drive', text(look))))
        return out
    if stage == 'native':
        out = [('m56-n-off', (*CHART, '--drive', keys()))]
        out += [('m56-u-style0-check', jobs('page')[1][1])]     # 35MM NEGATIVE's corrected value edge
        out += [(f'm56-n-{name}', shot(CHART, 1, i)) for i, name in enumerate(STYLES)]
        out += [(f'm56-n-off-style{i}', shot(CHART, 0, i)) for i in (1, 4)]         # BORDERS OFF ignores STYLE
        out += [(f'm56-n-negative-size{k}', shot(CHART, 1, 0, k=k)) for k in range(1, 9)]
        out += [(f'm56-n-{name}-l169', shot(CHART, 1, i, k=1)) for i, name in enumerate(STYLES)]
        out += [(f'm56-n-{name}-s11', shot(CHART, 1, i, k=8)) for i, name in enumerate(STYLES)]
        out += [('m56-n-raw-l32', shot(CHART, 1, 0, before=QUALITY)), ('m56-n-raw-l32-off', (*CHART, '--drive', text(QUALITY + keys().split()))),
                ('m56-n-raw-s11', shot(CHART, 1, 4, k=8, before=QUALITY)),
                ('m56-n-scene-provia', shot(SCENE, 1, 0)), ('m56-n-scene-eterna', shot(SCENE, 1, 1, film=14)),
                ('m56-n-scene-acros', shot(SCENE, 1, 0, film=20)),
                ('m56-n-scene-card200', ('--media', OUT / 'build7', '--film-scene', 0.67, '--recipe-card', films_card(), *PEEK,
                                         '--drive', text(keys(EVERY[:8] + (2, 1, 1), film=24).split() + borders(1, 0)))),
                ('m56-n-scene-every', shot(SCENE, 1, 4, film=14, values=EVERY)),
                ('m56-n-scene-every-noborder', (*SCENE, '--drive', keys(EVERY, film=14))),
                ('m56-n-recipe', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--drive', text(recipes(0)))),
                ('m56-n-manual-velvia', shot(CHART, 1, 1, film=3)),
                ('m56-n-save', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--save-media', '--drive',
                                text(borders(1, 3, CREATIVE_ROW) + tab(5, 37) + [OK, OK, 'SHOW', 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2'])))]
        for choice in ('ok', 'cancel', 'back'):
            out.append((f'm56-n-reset-{choice}', (*CHART, '--drive', text(keys(EVERY).split() + borders(1, 2) + reset(choice)))))
        for slot, style in ((2, 0), (3, 1), (4, 2), (5, 3), (6, 4), (7, 0)):
            out.append((f'm56-n-c{slot}', (*CHART, '--drive', text(borders(1, style) + save(slot) + borders(0, 0) + select(slot)))))
            # The slot runs choose no film or effects, so they save and recall build7's ASTIA (1)
            # ... and build7's live effects (grain WEAK, FX BLUE WEAK), which the slot saves with the border.
            out.append((f'm56-n-manual-c{slot}', shot(CHART, 1, style, film=1, values=(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0))))
        out += [('m56-n-keep', (*CHART, '--save-media', '--drive', text(borders(1, 4)))),
                ('m56-n-tabs', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(['OPEN', 'LEFT', 'CURSOR', 'SHOW'] + ['DOWN', 'CURSOR', 'SHOW'] * 9 + ['EXIT', 'PLAYBACK', 'WAIT2', 'OPEN', 'LEFT', 'CURSOR', 'SHOW'] + ['DOWN', 'CURSOR', 'SHOW'] * 5 + ['EXIT', 'PLAYBACK'])))]
        return out
    if stage == 'native-b':
        return [('m56-n-keep-b', ('--media', OUT / 'm56-n-keep', '--chart', *PEEK, '--drive', 'WAIT2'))]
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
