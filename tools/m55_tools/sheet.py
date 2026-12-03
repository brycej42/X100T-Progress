# SPDX-License-Identifier: GPL-2.0-or-later
"""M55 sheets: reports/m55-prov/sheet-leaks.png (native LIGHT LEAKS on the chart and the camera-side scene, the same scenes
across settings) and reports/m55-prov/sheet-menu.png (the FILM EFFECTS and LIGHT LEAKS pages, values right-aligned).
Usage: python reports/m55_tools/sheet.py"""
from pathlib import Path

from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m55-prov'
SHOTS = [('m55-n-off', 'chart: OFF'), ('m55-c-100', 'SUBTLE WARM'), ('m55-n-strong-warm', 'STRONG WARM'), ('m55-c-210', 'STRONG RED'),
         ('m55-c-220', 'STRONG RAINBOW'), ('m55-n-expired', 'EXPIRED only'), ('m55-c-201', 'STRONG WARM + EXPIRED'),
         ('m55-n-strong-rainbow-expired', 'STRONG RAINBOW + EXPIRED'), ('m55-n-scene-provia', 'scene PROVIA STRONG WARM + EXPIRED'),
         ('m55-n-scene-eterna', 'scene ETERNA STRONG RAINBOW'), ('m55-n-scene-acros', 'scene ACROS STRONG + EXPIRED (mono)'),
         ('m55-n-scene-every', 'scene ETERNA every effect + leaks')]


def tile(path, title, size=(360, 240)):
    t = Image.new('RGB', (size[0], size[1] + 20), 'white')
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
    grid([tile(sorted((RUNS / r).glob('DSCF*.JPG'))[-1], t) for r, t in SHOTS], 4,
         'M55 native LIGHT LEAKS (FILM EFFECTS > LIGHT LEAKS; original implementation; emulator, fixed seed, X-E2 sensor data)', OUT / 'sheet-leaks.png')
    frames = sorted((RUNS / 'm55-u-page-final').glob('drive-*-panel.png')) + sorted((RUNS / 'm55-u-values-final').glob('drive-*-panel.png'))
    grid([tile(f, f.parent.name + ' ' + f.name[:8]) for f in frames], 5, 'M55 native menu: FILM EFFECTS and LIGHT LEAKS', OUT / 'sheet-menu.png')
    print('sheets written')


if __name__ == '__main__':
    main()
