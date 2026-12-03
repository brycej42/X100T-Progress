# SPDX-License-Identifier: GPL-2.0-or-later
"""M54: LIGHT LEAKS comparison sheet (reports/m54-prov/sheet-leaks.png) and the SET-UP navigation sheet
(reports/m54-prov/sheet-navigation.png). Tiles are each run's newest decoded JPEG or panel frame, resampled.
Usage: python reports/m54_tools/sheet.py"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m54-prov'
LEAKS = [('m54-l-off', 'chart: OFF'), ('m54-l-subtle-warm', 'SUBTLE WARM'), ('m54-l-strong-warm', 'STRONG WARM'),
         ('m54-l-strong-red', 'STRONG RED'), ('m54-l-strong-rainbow', 'STRONG RAINBOW'), ('m54-l-expired', 'EXPIRED only'),
         ('m54-l-strong-warm-expired', 'STRONG WARM + EXPIRED'), ('m54-l-scene-provia', 'scene PROVIA STRONG WARM'),
         ('m54-l-scene-acros', 'scene ACROS STRONG WARM (mono)'), ('m54-l-scene-acros-expired', 'scene ACROS + EXPIRED'),
         ('m54-l-scene-eterna-every-off', 'scene ETERNA every effect'), ('m54-l-scene-eterna-every', '... + STRONG RAINBOW + EXPIRED')]


def tile(path, title, size=(360, 240)):
    t = Image.new('RGB', (size[0], size[1] + 20), 'white')
    if path:
        t.paste(Image.open(path).convert('RGB').resize(size, Image.BOX), (0, 20))
    ImageDraw.Draw(t).text((4, 4), title, fill='black')
    return t


def grid(tiles, columns, title, path):
    w, h = tiles[0].size
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * (w + 6) + 6, rows * (h + 6) + 34), 'white')
    ImageDraw.Draw(sheet).text((8, 8), title, fill='black')
    for i, t in enumerate(tiles):
        sheet.paste(t, (6 + (i % columns) * (w + 6), 30 + (i // columns) * (h + 6)))
    sheet.save(path)


def main():
    tiles = [tile(sorted((RUNS / r).glob('DSCF*.JPG'))[-1], t) for r, t in LEAKS]
    grid(tiles, 4, 'M54 LIGHT LEAKS (original implementation, emulator, fixed seed; test control, not yet a native setting)',
         OUT / 'sheet-leaks.png')
    nav = [(RUNS / 'm54-n-column-stock', 'control: column on SET-UP 3'), (RUNS / 'm54-n-column', 'mod: column on SET-UP 3 (scrolled)')]
    frames = [tile(sorted(d.glob('drive-*-panel.png'))[1], t, (360, 240)) for d, t in nav]
    frames += [tile(sorted((RUNS / f'm54-n-setup{n}').glob('drive-*-panel.png'))[0], f'ROW{8 + n}: SET-UP {n}', (360, 240)) for n in (1, 2, 3)]
    grid(frames, 5, 'M54 SET-UP navigation: tab cursor 9-11', OUT / 'sheet-navigation.png')
    print('sheets written')


if __name__ == '__main__':
    main()
