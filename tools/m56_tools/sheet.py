# SPDX-License-Identifier: GPL-2.0-or-later
"""M56 sheets (emulator screenshots and decoded JPEGs, nothing proposed): reports/m56-prov/sheet-borders.png (every style at
L 3:2, L 16:9 and S 1:1 on the chart), sheet-combined.png (camera-side scene: films, card film, every effect + leaks +
border) and sheet-menu.png (SHOOTING MENU 6, CREATIVE EFFECTS, FILM BORDERS and its lists).
Usage: python reports/m56_tools/sheet.py"""
from pathlib import Path

from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m56-prov'
STYLES = (('negative', '35MM NEGATIVE'), ('slide', '35MM SLIDE'), ('instant', 'INSTANT'), ('thin', 'THIN BLACK'), ('conversion', '35-TO-120'))


def tile(path, title, box=(300, 200)):
    im = Image.open(path).convert('RGB')
    im.thumbnail(box, Image.BOX)
    t = Image.new('RGB', (box[0], box[1] + 18), 'white')
    t.paste(im, ((box[0] - im.width) // 2, 18 + (box[1] - im.height) // 2))
    ImageDraw.Draw(t).text((4, 3), title, fill='black')
    return t


def grid(tiles, columns, title, path):
    w, h = tiles[0].size
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * (w + 6) + 6, rows * (h + 6) + 32), 'white')
    ImageDraw.Draw(sheet).text((8, 8), title, fill='black')
    for i, t in enumerate(tiles):
        sheet.paste(t, (6 + (i % columns) * (w + 6), 28 + (i // columns) * (h + 6)))
    sheet.save(path)


def jpeg(run):
    return sorted((RUNS / run).glob('DSCF*.JPG'))[-1]


def main():
    tiles = []
    for suffix, label in (('', 'L 3:2'), ('-l169', 'L 16:9'), ('-s11', 'S 1:1')):
        tiles += [tile(jpeg(f'm56-n-{name}{suffix}'), f'{title} {label}') for name, title in STYLES]
    grid(tiles, 5, 'M56 FILM BORDERS (native, original implementation; emulator JPEGs)', OUT / 'sheet-borders.png')
    combined = [('m56-n-scene-provia', 'PROVIA 35MM NEGATIVE'), ('m56-n-scene-eterna', 'ETERNA 35MM SLIDE'),
                ('m56-n-scene-acros', 'ACROS 35MM NEGATIVE'), ('m56-n-scene-card200', 'card film 200, effects + leaks + NEGATIVE'),
                ('m56-n-scene-every-noborder', 'ETERNA every effect + leaks'), ('m56-n-scene-every', '... + 35-TO-120'),
                ('m56-n-recipe', 'recipe: Velvia, borders on, slide'), ('m56-n-keep-b', 'after cold boot: 35-TO-120 kept')]
    grid([tile(jpeg(r), t) for r, t in combined], 4, 'M56 combined creative effects (emulator; X-E2 sensor data)', OUT / 'sheet-combined.png')
    frames = sorted((RUNS / 'm56-u-page-final').glob('drive-*-panel.png')) + [sorted((RUNS / f'm56-u-style{i}-final').glob('drive-*-panel.png'))[-1] for i in range(5)]
    grid([tile(f, f.parent.name + ' ' + f.name[:8], (240, 160)) for f in frames], 6, 'M56 native menu (emulator screenshots)', OUT / 'sheet-menu.png')
    print('sheets written')


if __name__ == '__main__':
    main()
