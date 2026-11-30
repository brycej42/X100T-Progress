# SPDX-License-Identifier: GPL-2.0-or-later
"""Fill candidate ranges with a sentinel before stock runs, then report every word that changed.

After Jake's X70 write-watch method (research/mod-region.md). This catches writes that a page hash
would miss, including zeros. It does not catch reads. Passing is evidence for one session only and
can never establish a safe region. No adapter. Emulator only.
"""
import argparse
import json
import os
from pathlib import Path
import struct

import numpy as np

from . import two_boot
from .film_capture import shoot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board

RANGES = ((0x4d0000, 0x600000), (0x7c0000, 0x840000), (0x4c4000, 0x4d0000), (0x63000, 0xa0000), (0xf3000, 0x130000))
SENTINEL = 0xa55a5aa5


def fill(board):
    for low, high in RANGES:
        board.write_memory(low, struct.pack('<I', SENTINEL) * ((high - low) // 4))


def changed(board):
    rows = []
    for low, high in RANGES:
        words = np.frombuffer(bytes(board.inspect_memory(low, high - low)), '<u4')
        where = np.flatnonzero(words != SENTINEL)
        rows.append(dict(range=[hex(low), hex(high)], changed_words=int(len(where)),
                         first=hex(low + int(where[0]) * 4) if len(where) else None, last=hex(low + int(where[-1]) * 4) if len(where) else None))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes() if source else NAND.read_bytes(), (source / 'packet.txt').read_text() if source else two_boot.JAKE_RECORDED_PACKET,
                      args.output, (source / 'card.bin').read_bytes() if source else CARD.read_bytes())
    board = rec.board
    report = dict(limits='Writes only, one session, no reads. Not proof of safety.', filled_at_instruction=board.instructions)
    fill(board)
    board.run(150_000_000)
    stages = [dict(stage='rec', modes=modes(board), rows=changed(board))]
    try:
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)
        stages.append(dict(stage='photo', rows=changed(board)))
        rec.tap('K_PLAY', 4)
        rec.tap('K_PLAY', 3)
        for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
            rec.tap(key, 0.8)
        shoot(rec)
        hold(board, 20)
        stages.append(dict(stage='bracket', modes=modes(board), rows=changed(board)))
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
        stages.append(dict(stage='at failure', instructions=board.instructions, rows=changed(board)))
    report['stages'] = stages
    (args.output / 'sentinel.json').write_text(json.dumps(report, indent=1))
    print(report['filled_at_instruction'], json.dumps(stages[-1]['rows']))


if __name__ == '__main__':
    main()
