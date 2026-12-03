# SPDX-License-Identifier: GPL-2.0-or-later
"""M52: comparison sheets on the camera-side scene. Each tile is a run's newest decoded JPEG resampled to 360 x 240 (box
filter), labeled with its film and status. Same scene, exposure (scale 0.67), white balance (AUTO, stock default) and
effects off in every tile. Emulator output with X-E2 sensor data: no tile shows X100T or Fujifilm color.

Writes reports/m52-prov/sheet-films.png (every native film, M52 adapter) and reports/m52-prov/sheet-changed.png (the four
changed films, M51 against M52, with stock PROVIA).
Usage: python reports/m52_tools/sheet.py"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'reports')]
from m52_tools.measure import jpeg  # noqa: E402
from m52_tools.runs import ADDED, STOCK  # noqa: E402

TILE, LABEL = (360, 240), 22
OUT = DEV / 'reports/m52-prov'
STATUS = {'eterna': 'approximation (M52 relative)', 'bleach-bypass': 'approximation (M52 relative)',
          'nostalgic-neg': 'approximation (M52 relative)', 'reala-ace': 'approximation (M52 relative)',
          'classic-neg': 'approximation (X70 calibration)', 'acros': 'prototype', 'acros-ye': 'prototype',
          'acros-r': 'prototype', 'acros-g': 'prototype', 'sepia': 'stock (tint not emulated)'}


def tile(run, title):
    image = Image.new('RGB', (TILE[0], TILE[1] + LABEL), 'white')
    path = jpeg(run)
    if path:
        image.paste(Image.open(path).convert('RGB').resize(TILE, Image.BOX), (0, LABEL))
    ImageDraw.Draw(image).text((4, 5), title, fill='black')
    return image


def grid(tiles, columns, title):
    rows = (len(tiles) + columns - 1) // columns
    w, h = tiles[0].size
    sheet = Image.new('RGB', (columns * w + (columns + 1) * 6, rows * h + (rows + 1) * 6 + 28), 'white')
    ImageDraw.Draw(sheet).text((8, 8), title, fill='black')
    for i, t in enumerate(tiles):
        sheet.paste(t, (6 + (i % columns) * (w + 6), 34 + (i // columns) * (h + 6)))
    return sheet


def main():
    films = [tile('m52-a-' + slug, f"{slug} ({value}): {STATUS.get(slug, 'stock' if (slug, value) in STOCK else 'added')}")
             for slug, value in STOCK + ADDED]
    grid(films, 5, 'M52 camera-side scene, every native film, effects off, emulator (X-E2 sensor data). '
                   'Approximations are labeled; none is reference-matched.').save(OUT / 'sheet-films.png')
    changed = [tile('m52-a-provia', 'stock PROVIA')]
    for slug in ('eterna', 'bleach-bypass', 'nostalgic-neg', 'reala-ace'):
        changed += [tile('m52-b-' + slug, slug + ' M51 (direct port)'), tile('m52-a-' + slug, slug + ' M52 (relative)')]
    grid(changed, 3, 'M51 direct port against M52 relative transfer, same scene and settings').save(OUT / 'sheet-changed.png')
    print('sheets written')


if __name__ == '__main__':
    main()
