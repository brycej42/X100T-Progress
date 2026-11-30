# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock photographs under different films, on one declared synthetic scene.

Emulator only. Films are selected through the native menu and the shutter is the
stock two-stage release. The still model is shared EXR2 code with borrowed X-E2
sensor data, so differences show parameters taking effect, not X100T color.
"""
import argparse
import hashlib
import json
from pathlib import Path

from fujimod._native.emulator import CardMedium
import numpy as np
from PIL import Image
from tools.emulator.prepare.card import CardFiles

from .first_start import hold, modes
from .rec_film import Rec
from .rec_sweep import select_next
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved

PATCHES = ((150, 60, 60), (60, 130, 70), (60, 80, 150), (150, 140, 60), (70, 130, 140), (140, 70, 130),
           (110, 110, 110), (170, 150, 130), (90, 70, 60), (60, 90, 110), (130, 150, 90), (160, 120, 140))
FILMS_TO_SHOOT = 4
GRID = (4, 3)


def patch_scene(width=720, height=480, scale=1.0):
    """Twelve muted patches; scale dims them, because the fixed metering overexposes."""
    columns, rows = GRID
    image = Image.new('RGB', (width, height))
    for index, color in enumerate(PATCHES):
        left, top = index % columns * width // columns, index // columns * height // rows
        image.paste(tuple(int(value * scale) for value in color), (left, top, left + width // columns, top + height // rows))
    return image


def patch_means(path):
    """Mean RGB at each patch center, away from edges."""
    pixels = np.asarray(Image.open(path).convert('RGB'), float)
    height, width = pixels.shape[:2]
    columns, rows = GRID
    rows_out = []
    for index in range(len(PATCHES)):
        x = int((index % columns + 0.5) * width / columns)
        y = int((index // columns + 0.5) * height / rows)
        rows_out.append(pixels[y - 60:y + 60, x - 60:x + 60].mean((0, 1)).round(2).tolist())
    return rows_out


def shoot(rec):
    board = rec.board
    contact(rec, S1, PRESSED)
    hold(board, 2.5)
    contact(rec, S2, PRESSED)
    hold(board, 0.3)
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    hold(board, 14)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nand', type=Path, required=True)
    parser.add_argument('--card', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--films', type=int, default=FILMS_TO_SHOOT)
    parser.add_argument('--scale', type=float, default=1.0)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = Rec(args.nand.read_bytes(), args.output, card=True, capture=2, scene=patch_scene(scale=args.scale))
    CardFiles.for_board(rec.board).retain(CardMedium.restored(args.card.read_bytes()), True, False)
    rec.board.run(150_000_000)
    rows, failure, known = [], None, set()
    try:
        for index in range(args.films):
            if index:
                select_next(rec)
            state = modes(rec.board)
            shoot(rec)
            photos = saved(rec.board, args.output)
            fresh = [item for item in photos if item['path'] not in known]
            known.update(item['path'] for item in fresh)
            name = Path(fresh[-1]['path']).name
            rows.append(dict(fsim=state['fsim'], file=name, sha256=fresh[-1]['sha256'], bytes=fresh[-1]['bytes'],
                             patches=patch_means(args.output / name)))
            print(rows[-1]['fsim'], name, rows[-1]['sha256'][:12], rows[-1]['bytes'], rows[-1]['patches'][0], flush=True)
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
        print('FAILED', failure[:300], modes(rec.board), flush=True)
    (args.output / 'film-capture.json').write_text(json.dumps(dict(rows=rows, failure=failure), indent=1))


if __name__ == '__main__':
    main()
