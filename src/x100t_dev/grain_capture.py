# SPDX-License-Identifier: GPL-2.0-or-later
"""Apply grain to the developed plane between stock development and stock JPEG encoding.

Evidence level: host-computed grain written into emulated RAM, then stock encoding under emulation.
It shows the plane can feed the encoder in this emulator. It says nothing about CPU time, caches or
races on hardware, and no firmware code runs the grain.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time

import numpy as np

from . import grain_engine as grain, two_boot
from .film_bracket_run import FACE_RESULT_TICKS
from .film_capture import patch_means
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .plane_probe import HEIGHT, PLANE, WIDTH, run_to_warp
from .power_cycle import start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved

PITCH = 9888


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--strength', default='off', choices=('none', 'off', 'weak', 'strong'))
    parser.add_argument('--size', default='small', choices=('small', 'large'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = None
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    board.run(150_000_000)
    contact(rec, S1, PRESSED)
    hold(board, 2.5)
    contact(rec, S2, PRESSED)
    rows = run_to_warp(board, 3)
    report = dict(args=vars(args) | dict(output=str(args.output)), stopped=modes(board))
    if args.strength != 'none':
        raw = np.frombuffer(bytes(board.inspect_memory(PLANE, PITCH * HEIGHT)), np.uint8)
        report['plane_sha256'] = hashlib.sha256(raw.tobytes()).hexdigest()
        started = time.perf_counter()
        changed = grain.apply_plane(raw, WIDTH, HEIGHT, PITCH, grain.Setting(args.strength, args.size))
        report['host_seconds'] = round(time.perf_counter() - started, 3)
        report['bytes_changed'] = int(np.count_nonzero(changed != raw))
        board.write_memory(PLANE, changed.tobytes())
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    hold(board, 16)
    report['after'] = modes(board)
    photos = saved(board, args.output)
    report['photos'] = [dict(file=Path(p['path']).name, sha256=p['sha256']) for p in photos]
    if photos:
        path = args.output / Path(photos[-1]['path']).name
        report['bytes'] = path.stat().st_size
        report['patches'] = patch_means(path)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print({k: v for k, v in report.items() if k not in ('patches', 'args')}, len(rows))


if __name__ == '__main__':
    main()
