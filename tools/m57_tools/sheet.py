# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 sheets (emulator screenshots and decoded JPEGs, nothing proposed): reports/m57-prov/sheet-stamp.png (formats, styles,
corners and clocks: the whole frame and a crop of the stamp's corner), sheet-borders.png (every border style with a stamp),
sheet-combined.png (films, card film, every effect, recipe, cold boot) and sheet-menu.png (CREATIVE EFFECTS, DATE STAMP and its
lists). Usage: python reports/m57_tools/sheet.py"""
import sys
from pathlib import Path

from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'reports')]
from m56_tools.sheet import grid, jpeg, tile  # noqa: E402

RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m57-prov'
BORDERS = ('35MM NEGATIVE', '35MM SLIDE', 'INSTANT', 'THIN BLACK', '35-TO-120')


def corner(run, title, left=False, box=(300, 200)):
    """The stamp's corner at full resolution: the bottom 12 % and the outer 40 % of the frame."""
    im = Image.open(jpeg(run)).convert('RGB')
    w, h = im.size
    x0 = 0 if left else int(w * 0.6)
    crop = im.crop((x0, int(h * 0.88), x0 + int(w * 0.4), h))
    path = OUT / 'crops' / f'{run}.png'
    path.parent.mkdir(parents=True, exist_ok=True)
    crop.save(path)
    return tile(path, title, box)


def main():
    stamps = [('m57-n-format0', "'YY MM DD, ORANGE LED", False), ('m57-n-format1', "DD MM 'YY", False), ('m57-n-format2', "MM DD 'YY", False),
              ('m57-n-format3', 'TIME', False), ('m57-n-style1', 'WHITE', False), ('m57-n-style2', 'YELLOW', False),
              ('m57-n-left', 'BOTTOM LEFT', True), ('m57-n-left-time', 'BOTTOM LEFT, TIME, WHITE', True),
              ('m57-n-clock-single', "clock 2026-01-04 07:05", False), ('m57-n-clock-leap', 'clock 2024-02-29 (DD MM)', False),
              ('m57-n-clock-y50', 'clock 2050-12-31', False), ('m57-n-clock-zero', 'clock 0 (2000-01-01)', False)]
    tiles = []
    for run, title, left in stamps:
        tiles += [tile(jpeg(run), title), corner(run, title + ' (crop)', left)]
    grid(tiles, 6, 'M57 DATE STAMP (native, original implementation; emulator JPEGs; fixed emulated clocks)', OUT / 'sheet-stamp.png')
    tiles = [tile(jpeg(f'm57-n-border{b}'), f'{BORDERS[b]} + stamp L 3:2') for b in range(5)]
    tiles += [tile(jpeg(f'm57-n-border{b}-s11'), f'{BORDERS[b]} + stamp S 1:1 left') for b in (0, 2, 4)]
    tiles += [tile(jpeg(f'm57-n-size{k}'), f'size {k}') for k in (1, 4, 7)]
    grid(tiles, 4, 'M57 DATE STAMP with FILM BORDERS and sizes (emulator JPEGs)', OUT / 'sheet-borders.png')
    combined = [('m57-n-scene-provia', 'PROVIA'), ('m57-n-scene-acros', 'ACROS, WHITE'), ('m57-n-scene-card200', 'card film 200, every effect, YELLOW'),
                ('m57-n-scene-every-nostamp', 'ETERNA every effect + leaks + 35-TO-120'), ('m57-n-scene-every', '... + TIME'),
                ('m57-n-recipe', 'recipe: Velvia, yellow, DD MM, left'), ('m57-n-keep-b', 'after cold boot: MM DD, left')]
    tiles = [tile(jpeg(r), t) for r, t in combined] + [corner('m57-n-scene-every', 'every effect + TIME (crop)')]
    grid(tiles, 4, 'M57 combined creative effects (emulator; X-E2 sensor data)', OUT / 'sheet-combined.png')
    frames = sorted((RUNS / 'm57-u-page').glob('drive-*-panel.png')) + [sorted((RUNS / f'm57-u-values{i}-final').glob('drive-*-panel.png'))[-1] for i in range(4)]
    grid([tile(f, f.parent.name + ' ' + f.name[:8], (240, 160)) for f in frames], 6, 'M57 native menu (emulator screenshots)', OUT / 'sheet-menu.png')
    print('sheets written')


if __name__ == '__main__':
    main()
