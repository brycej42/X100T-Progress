# SPDX-License-Identifier: GPL-2.0-or-later
"""Does stock touch group 0x22's slots without a registry record? Fill them at REC and watch a session.

No adapter and no effects. A slot that changes while stock's bitmap and records never showed it busy
would mean an unregistered user, and a lease there would be unsafe. Emulator only.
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
from .lease_survey import BITMAPS, group_address
from .power_cycle import start_board
from .rec_sweep import navigate_to_film_row
from .still_effects import u32

GROUP = 0x22
SENTINEL = 0xa55a5aa5


def slots(board):
    at = group_address(board, GROUP)
    _, count, _, _, entries = struct.unpack('<IhHiI', bytes(board.inspect_memory(at, 16)))
    rows = []
    for slot in range(count):
        entry = struct.unpack('<7I', bytes(board.inspect_memory(entries + slot * 28, 28)))
        rows.append((slot, entry[1] & 0x3fffffff, entry[2]))
    return rows


def changed(board, rows):
    out = {}
    for slot, start, size in rows:
        words = np.frombuffer(bytes(board.inspect_memory(start, size // 4 * 4)), '<u4')
        where = int(np.count_nonzero(words != SENTINEL))
        if where:
            out[slot] = where
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path)
    parser.add_argument('--raw', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes() if source else NAND.read_bytes(), (source / 'packet.txt').read_text() if source else two_boot.JAKE_RECORDED_PACKET,
                      args.output, (source / 'card.bin').read_bytes() if source else CARD.read_bytes())
    board = rec.board
    board.run(150_000_000)
    rows = slots(board)
    report = dict(failure=None, group=hex(GROUP), slots=len(rows), low=hex(min(r[1] for r in rows)), high=hex(max(r[1] + r[2] for r in rows)), stages=[])
    for slot, start, size in rows:
        board.write_memory(start, struct.pack('<I', SENTINEL) * (size // 4))

    def bitmap():
        return bytes(board.inspect_memory(BITMAPS + GROUP * 26, 26)).hex()

    def stage(name):
        row = dict(stage=name, bitmap=bitmap(), changed=changed(board, rows), modes=modes(board))
        report['stages'].append(row)
        print(name, len(row['changed']), sorted(row['changed'].items())[:10], flush=True)

    try:
        stage('filled')
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)
        stage('photo')
        rec.tap('K_PLAY', 4)
        rec.tap('RIGHT', 1.5)
        rec.tap('K_PLAY', 3)
        stage('playback')
        for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
            rec.tap(key, 0.8)
        shoot(rec)
        hold(board, 20)
        stage('bracket')
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1, default=str))
    print(report['failure'], report['slots'], report['low'], report['high'])


if __name__ == '__main__':
    main()
