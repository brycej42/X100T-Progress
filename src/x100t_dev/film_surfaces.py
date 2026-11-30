# SPDX-License-Identifier: GPL-2.0-or-later
"""Every visible film on every surface that names it, by native keys. Emulator only.

Each film gets one session: info screen, Q, SELECT and EDIT/SAVE lists, and the slot page.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import glob
import json
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image

from .custom_run import CUSTOM_TAB, EDIT_ROW, OK, SELECT_ROW, BACK, save, tab, text

ENGLISH = Path('reports/film-ui/lang/english3')
FILMS = (0, 1, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23)
SURFACES = ('info', 'film row', 'picker', 'q', 'edit list', 'slot page', 'select list')


def script(film):
    keys = [f'FILM{film}', 'SHOW', 'OPEN', 'SHOW', OK, 'SHOW', BACK, 'EXIT', 'K_Q', 'SHOW', BACK] + save(1)
    keys += tab(CUSTOM_TAB, EDIT_ROW) + [OK, 'SHOW', OK, 'SHOW', BACK, BACK, f'ROW{SELECT_ROW}', OK, 'SHOW', BACK, 'EXIT']
    return text(keys)


def one(root, film):
    output = root / f'film{film}'
    if (output / 'run.json').exists():
        return film, 0
    log = open(root / f'film{film}.log', 'w')
    command = [sys.executable, '-m', 'x100t_dev.launch', '--', '-m', 'x100t_dev.still_effects', '--output', str(output), '--native', '--media', str(ENGLISH), '--shots', '0', '--drive', script(film)]
    return film, subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=os.environ).returncode


def sheet(root, films=FILMS):
    """Rows are films, columns are surfaces."""
    width, height = 300, 200
    canvas = Image.new('RGB', (width * len(SURFACES), height * len(films)), (30, 30, 30))
    for row, film in enumerate(films):
        for column, path in enumerate(sorted(glob.glob(str(root / f'film{film}/drive-*-panel.png')))[:len(SURFACES)]):
            canvas.paste(Image.open(path).convert('RGB').resize((width, height)), (column * width, row * height))
    canvas.save(root / 'sheet.png')
    for index in range(0, len(films), 5):
        canvas.crop((0, index * height, width * len(SURFACES), (index + 5) * height)).save(root / f'sheet-{index // 5}.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=10)
    parser.add_argument('--films', type=int, nargs='*', default=FILMS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.workers) as pool:
        for film, code in pool.map(lambda film: one(args.output, film), args.films):
            print(film, code, flush=True)
    sheet(args.output, args.films)


if __name__ == '__main__':
    main()
