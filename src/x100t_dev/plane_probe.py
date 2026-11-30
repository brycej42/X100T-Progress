# SPDX-License-Identifier: GPL-2.0-or-later
"""Stop a stock single capture between development and JPEG encoding, and read the developed plane.

Stepping stops on a stock register write seen in the MMIO watch. Nothing is patched. Emulator only.
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from tools.emulator.prepare.exr2 import MmioWindow

from . import two_boot
from .film_bracket_run import FACE_RESULT_TICKS
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved

WARP = (0xfff65000, 0xfff65150)
ENCODER = (0xfff62000, 0xfff62130)
STILL = (0xfff40000, 0xfff40100)
WARP_SOURCE = 0xfff65010
STEP = 200_000
PLANE = 0x46a0e7c0
PITCH_CANDIDATES = (9888, 9792)
WIDTH, HEIGHT = 4896, 3264


def run_to_warp(board, count, limit=40_000_000_000):
    """Run until the count-th write to the warp source register. Returns the writes seen."""
    seen, rows, start = 0, [], board.instructions
    while board.instructions - start < limit:
        board.begin_mmio_watch((MmioWindow(*WARP), MmioWindow(*ENCODER), MmioWindow(*STILL)), limit=20_000)
        board.run(STEP)
        for row in board.end_mmio_watch():
            if row.operation.value == 'write':
                rows.append([hex(row.address), hex(row.value), hex(row.pc), row.tick])
                seen += row.address == WARP_SOURCE
        if seen >= count:
            return rows
    raise RuntimeError(f'Warp source written {seen} times only')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stop-at', type=int, default=3)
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
    rows = run_to_warp(board, args.stop_at)
    report = dict(stopped=modes(board), rows=rows)
    raw = bytes(board.inspect_memory(PLANE, 9888 * 64))
    np.save(args.output / 'first-lines.npy', np.frombuffer(raw, np.uint8))
    report['nonzero'] = int(np.count_nonzero(np.frombuffer(raw, np.uint8)))
    report['sample'] = raw[9888 * 32:9888 * 32 + 32].hex()
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    hold(board, 16)
    report['photos'] = [Path(item['path']).name for item in saved(board, args.output)]
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print({k: v for k, v in report.items() if k != 'rows'}, len(rows))


if __name__ == '__main__':
    main()
