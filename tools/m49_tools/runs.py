# SPDX-License-Identifier: GPL-2.0-or-later
"""M49 run plan: the native recipe library. Full emulated boots of build7 through x100t_dev.launch (approved fork
plus code_buffer_commit), --native, chart shots. Cards: reports/m49-prov/cards (make_cards.py). Emulator only; no camera.

Stages:
  library   browse only (first and last rows, BACK); apply Classic Chrome Street (stock film + effects), Acros Grain
            (added film), Card Film 200 (card film), Hidden Velvia (hidden film), Every Effect (every effect);
            Every Effect as RAW+JPEG; Every Effect with the card saved for restart; the empty and the 40-recipe cards;
            C2 (the favorite B_CC.JSN) through stock's SELECT CUSTOM SETTING; FILM EFFECTS RESET after a recipe
  manual    the same settings chosen by hand on the default card: CC + effects, Acros + grain, Eterna + every effect,
            and Eterna + every effect as RAW+JPEG; card film 200 by hand on the empty card (which carries it)
  restart   cold boot from m49-lib-persist's saved card: the page, then a shot
Usage: python reports/m49_tools/runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import CHART, QUALITY, keys, run  # noqa: E402
from m48_tools.reset_keys import confirm, pages  # noqa: E402
from x100t_dev.custom_run import BACK, EFFECTS_TAB, OK, OUT, RECIPES_ROW, select, tab, text  # noqa: E402

CARDS = DEV / 'reports/m49-prov/cards'
PEEK = ('--peek', DEV / 'reports/m49_tools/peek-library.json')
# Library positions (file-name order) on the library card.
POSITIONS = dict(cc=1, acros=2, card=3, velvia=4, long=5, every=8, cafe=9)
LAST = 9
# Manual equivalents: (film value, effect values in stored order).
MANUAL = dict(cc=(13, (0, 0, 2, 0, 2, 1, 0, 0)), acros=(20, (2, 1, 0, 0, 0, 0, 0, 0)), every=(14, (2, 1, 4, 2, 2, 2, 2, 7)))


def card(name):
    return ('--media', OUT / 'build7', '--recipe-card', CARDS / f'{name}.json', *PEEK)


def recipes(row=None):
    """The RECIPES list; with a row, OK on it (apply)."""
    keys_ = tab(EFFECTS_TAB, RECIPES_ROW) + [OK, 'SHOW']
    if row is None:
        return keys_ + [BACK, 'EXIT']
    return keys_ + [f'ROW{row}', 'SHOW', OK, 'SHOW', 'EXIT']


def jobs(stage):
    if stage == 'library':
        browse = tab(EFFECTS_TAB, RECIPES_ROW) + [OK, 'ROW0', 'SHOW', f'ROW{LAST}', 'SHOW', BACK, 'SHOW', 'EXIT']
        out = [('m49-lib-browse', (*card('library'), '--chart', '--drive', text(browse + pages())))]
        out += [(f'm49-lib-{name}', (*card('library'), '--chart', '--drive', text(recipes(row) + pages())))
                for name, row in POSITIONS.items() if name not in ('long', 'cafe')]
        out.append(('m49-lib-every-raw', (*card('library'), '--chart', '--drive', text(QUALITY + recipes(POSITIONS['every'])))))
        out.append(('m49-lib-persist', (*card('library'), '--chart', '--save-media', '--halt', '--drive',
                                        text(recipes(POSITIONS['every']) + pages()))))
        out.append(('m49-lib-empty', (*card('empty'), '--chart', '--drive', text(tab(EFFECTS_TAB, 35) + ['SHOW', 'DOWN', 'SHOW', 'EXIT']))))
        many = tab(EFFECTS_TAB, RECIPES_ROW) + [OK, 'ROW0', 'SHOW', 'ROW20', 'ROW31', 'SHOW', OK, 'SHOW', 'EXIT']   # to_row moves 24 rows at most
        out.append(('m49-lib-many', (*card('many'), '--chart', '--drive', text(many))))
        out.append(('m49-lib-c2', (*card('library'), '--chart', '--drive', text(select(2) + pages()))))
        out.append(('m49-lib-reset', (*card('library'), '--chart', '--drive', text(recipes(POSITIONS['every']) + confirm() + pages()))))
        return out
    if stage == 'manual':
        out = [(f'm49-manual-{name}', (*CHART, '--drive', keys(values, film=film))) for name, (film, values) in MANUAL.items()]
        film, values = MANUAL['every']
        out.append(('m49-manual-every-raw', (*CHART, '--big-card', '--drive', keys(values, film=film, before=QUALITY))))
        # Card film 200 by hand, on the card that carries it and hides nothing (the picker's order is then complete).
        out.append(('m49-manual-card', (*card('empty'), '--chart', '--drive', keys((0,) * 8, film=24))))
        return out
    if stage == 'restart':
        return [('m49-lib-restart', ('--media', OUT / 'm49-lib-persist', '--chart', *PEEK, '--drive', text(pages())))]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('library', 'manual', 'restart'))
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
