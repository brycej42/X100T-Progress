# SPDX-License-Identifier: GPL-2.0-or-later
"""Reference shot: Taylor's oracle grain computed on the host, written to the plane, encoded by stock.

The counterpart of still_effects, for comparing final JPEGs. Host-computed pixels, stock encoder.
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from . import grain_reference, two_boot
from .film_bracket_run import FACE_RESULT_TICKS
from .film_capture import patch_means
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .plane_probe import HEIGHT, PLANE, run_to_warp
from .power_cycle import start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved
from .still_effects import DEFAULT_SEED, PITCH, SIZES, STRENGTHS

WIDTH = 4896


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--strength', required=True, choices=('weak', 'strong'))
    parser.add_argument('--size', required=True, choices=tuple(SIZES))
    parser.add_argument('--seed', type=lambda v: int(v, 0), default=DEFAULT_SEED)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = None
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes(), scale=1.0)
    board = rec.board
    board.run(150_000_000)
    contact(rec, S1, PRESSED)
    hold(board, 2.5)
    contact(rec, S2, PRESSED)
    run_to_warp(board, 3)
    rows = np.frombuffer(bytes(board.inspect_memory(PLANE, PITCH * HEIGHT)), np.uint8).reshape(HEIGHT, PITCH)
    out = grain_reference.apply(rows, WIDTH, STRENGTHS[args.strength], SIZES[args.size], args.seed)
    board.write_memory(PLANE, out.tobytes())
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    hold(board, 16)
    photos = saved(board, args.output)
    path = args.output / Path(photos[-1]['path']).name
    report = dict(strength=args.strength, size=args.size, seed=args.seed, bytes=path.stat().st_size, sha256=photos[-1]['sha256'], patches=patch_means(path), after=modes(board))
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print({key: value for key, value in report.items() if key != 'patches'})


if __name__ == '__main__':
    main()
