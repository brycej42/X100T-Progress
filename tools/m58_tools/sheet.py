# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 sheets (emulator screenshots and decoded JPEGs, nothing proposed): reports/m58-prov/sheet-negative.png (NEGATIVE on
all nine sizes, the positive, and the negative inverted back with the film's own levels), sheet-negative-borders.png (every
border style on the negative, stamps, RAW+JPEG), sheet-negative-films.png (PROVIA, ACROS, every effect, recipe, cold boot)
and sheet-menu.png (CREATIVE EFFECTS with NEGATIVE, the IMAGE QUALITY picker with ULTRAFINE). JPEG quality crops are
written by quality.py. Usage: python reports/m58_tools/sheet.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m56_tools.sheet import grid, jpeg, tile  # noqa: E402
from m58_tools.check import inverted  # noqa: E402

RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m58-prov'
BORDERS = ('35MM NEGATIVE', '35MM SLIDE', 'INSTANT', 'THIN BLACK', '35-TO-120')
SIZES = ('L 3:2', 'L 16:9', 'L 1:1', 'M 3:2', 'M 16:9', 'M 1:1', 'S 3:2', 'S 16:9', 'S 1:1')


def inverted_tile(run, title):
    path = OUT / 'crops' / f'{run}-inverted.png'
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(inverted(run), 0, 255).astype(np.uint8)).save(path)
    return tile(path, title)


def main():
    tiles = [tile(jpeg('m57-n-off'), 'positive (M57, NEGATIVE OFF)'), tile(jpeg('m58-n-on'), 'NEGATIVE L 3:2'),
             inverted_tile('m58-n-on', 'NEGATIVE inverted with the film levels')]
    tiles += [tile(jpeg(f'm58-n-size{k}'), f'NEGATIVE {SIZES[k]}') for k in range(1, 9)]
    grid(tiles, 4, 'M58 NEGATIVE (original orange-base model; emulator JPEGs)', OUT / 'sheet-negative.png')
    tiles = [tile(jpeg(f'm58-n-border{b}'), f'{BORDERS[b]} on the negative') for b in range(5)]
    tiles += [tile(jpeg('m58-n-border0-stamp'), '35MM NEGATIVE + stamp'), tile(jpeg('m58-n-border4-s11-stamp'), '35-TO-120 + stamp S 1:1'),
              tile(jpeg('m58-n-raw-l32'), 'RAW+JPEG L 3:2'), tile(jpeg('m58-n-raw-s11'), 'RAW+JPEG S 1:1')]
    grid(tiles, 3, 'M58 NEGATIVE with FILM BORDERS, DATE STAMP and RAW+JPEG (emulator JPEGs)', OUT / 'sheet-negative-borders.png')
    films = [('m58-n-scene-provia', 'PROVIA scene'), ('m58-n-scene-acros', 'ACROS scene'),
             ('m58-n-scene-every-positive', 'every effect, positive'), ('m58-n-scene-every', 'every effect + NEGATIVE + stamp'),
             ('m58-n-recipe', 'recipe key negative: on'), ('m58-n-c1', 'C1 recalled'), ('m58-n-keep-b', 'after cold boot')]
    tiles = [tile(jpeg(r), t) for r, t in films] + [inverted_tile('m58-n-scene-provia', 'PROVIA scene inverted')]
    grid(tiles, 4, 'M58 NEGATIVE with films, effects, recipes and persistence (emulator; X-E2 sensor data)', OUT / 'sheet-negative-films.png')
    frames = sorted((RUNS / 'm58-n-page').glob('drive-*-panel.png')) + sorted((RUNS / 'm58-q-page').glob('drive-*-panel.png'))
    frames += sorted((RUNS / 'm58-q-keep-b').glob('drive-*-panel.png'))
    grid([tile(f, f.parent.name + ' ' + f.name[:8], (240, 160)) for f in frames], 6, 'M58 native menus (emulator screenshots)', OUT / 'sheet-menu.png')
    print('sheets written')


if __name__ == '__main__':
    main()
