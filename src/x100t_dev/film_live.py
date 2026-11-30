# SPDX-License-Identifier: GPL-2.0-or-later
"""Render X100T live view from the film words stock code wrote to the FFF19000 bank.

Same design as emulator/testbed/film_scene.py. The renderer's only inputs are a
declared linear scene and bank writes seen on the bus, never firmware RAM. Colors
come from Jake's X70-fitted model, so this shows the parameters taking effect;
it is not a measurement of X100T rendering.
"""
import argparse
import hashlib
import json
from pathlib import Path

from emulator import film_stage
import numpy as np
from tools.emulator.prepare.exr2 import MmioWindow

from .first_start import hold, modes
from .rec_film import BANK, FILM_ROW, PANEL, Rec
from .two_boot import bars

BASE = film_stage.BASE
SCENE_PEAK = 2600.0


def linear_scene(image):
    """Declared linear camera RGB, in 12-bit curve-input units, from an sRGB image."""
    return (np.asarray(image.convert('RGB'), float) / 255) ** 2.2 * SCENE_PEAK


def to_rgb(y, cb, cr):
    """Full-range BT.601 to 8-bit RGB."""
    y, cb, cr = (np.asarray(plane, float) for plane in (y, cb, cr))
    rgb = np.stack((y + 1.402 * cr, y - 0.344136 * cb - 0.714136 * cr, y + 1.772 * cb), -1)
    return np.clip(np.round(rgb), 0, 255).astype(np.uint8)


def render(words, linear):
    return to_rgb(*film_stage.render(words, linear))


def bank_words(writes, words=None):
    """Latest word per bank offset from observed bus writes."""
    latest = dict(words or {})
    for row in writes:
        if row.operation.value == 'write':
            latest[row.address - BASE] = row.value
    return latest


def chroma(rgb):
    pixels = np.asarray(rgb, float)
    return float((pixels.max(2) - pixels.min(2)).mean())


class LiveFilm:
    def __init__(self, nand, output):
        self.rec = Rec(nand, output)
        self.board = self.rec.board
        self.linear = linear_scene(bars())
        self.words = {}
        self.board.begin_mmio_watch((MmioWindow(*BANK),), limit=2_000_000)

    def collect(self):
        self.words = bank_words(self.board.end_mmio_watch(), self.words)
        self.board.begin_mmio_watch((MmioWindow(*BANK),), limit=2_000_000)

    def show(self, name):
        self.collect()
        image = render(self.words, self.linear)
        self.board.set_live_rgb(image.shape[1], image.shape[0], image.tobytes())
        hold(self.board, 1.0)
        frame = self.board.scanout_main(PANEL, png=True)
        (self.rec.output / f'{name}-main.png').write_bytes(frame.png)
        panel = self.board.scanout(PANEL, png=True)
        (self.rec.output / f'{name}-panel.png').write_bytes(panel.png)
        return dict(name=name, **modes(self.board), words=len(self.words),
                    main_sha256=hashlib.sha256(frame.rgb.tobytes()).hexdigest(), main_chroma=round(chroma(frame.rgb), 2))

    def select_next_film(self):
        self.rec.open_menu()
        for _ in range(FILM_ROW):
            self.rec.tap('DOWN')
        self.rec.tap('EXE_M')
        self.rec.tap('DOWN')
        self.rec.tap('EXE_M')
        for _ in range(2):
            if self.board.inspect_memory(self.rec.menu_active, 1)[0]:
                self.rec.tap('DISP_B')
        hold(self.board, 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nand', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    live = LiveFilm(args.nand.read_bytes(), args.output)
    rows, failure = [], None
    try:
        live.board.run(150_000_000)
        rows.append(live.show('provia'))
        live.select_next_film()
        rows.append(live.show('velvia'))
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
    (args.output / 'film-live.json').write_text(json.dumps(dict(rows=rows, failure=failure), indent=1))
    for row in rows:
        print(row)
    print('failure', failure)


if __name__ == '__main__':
    main()
