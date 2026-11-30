# SPDX-License-Identifier: GPL-2.0-or-later
"""Record graphics copy descriptors through the sentinel session, and the call stack at any refusal.

No adapter, no sentinel fill and no change to the graphics model. Emulator only.
"""
import argparse
import json
import os
from pathlib import Path
import struct

from tools.emulator.prepare.exr2 import MmioWindow

from . import two_boot
from .film_capture import shoot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board

WINDOW = (0xfff79800, 0xfff79860)


def stack_returns(board, sp):
    raw = bytes(board.inspect_memory(sp, 4096))
    rows = []
    for index, word in enumerate(struct.unpack('<1024I', raw)):
        if 0x8a0400 <= word < 0x1d00000 and word % 4 == 0:
            previous = int.from_bytes(bytes(board.inspect_memory(word - 4, 4)), 'little')
            if previous >> 24 == 0xeb or previous & 0x0ffffff0 == 0x012fff30:
                rows.append([hex(sp + index * 4), hex(word)])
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
    report = dict(failure=None, steps=[])

    def step(name):
        report['steps'].append([name, board.instructions])
        rec.capture(name)

    board.run(150_000_000)
    board.begin_mmio_watch((MmioWindow(*WINDOW),), limit=400_000)
    try:
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)
        step('photo')
        rec.tap('K_PLAY', 4)
        step('playback')
        rec.tap('K_PLAY', 3)
        step('left-playback')
        for index, key in enumerate('DRIVE DOWN DOWN DOWN DOWN EXE_M'.split()):
            rec.tap(key, 0.8)
            step(f'drive-{index}-{key}')
        shoot(rec)
        hold(board, 20)
        step('bracket')
        report['final'] = modes(board)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
        report['stopped_at'] = board.instructions
        try:
            boundary = board.execution_boundary()
            report['boundary'] = str(boundary)[:1800]
            registers = boundary[3][0]
            report['registers'] = [hex(value) for value in registers]
            report['stack_returns'] = stack_returns(board, registers[1])
        except Exception as inner:
            report['boundary_error'] = f'{type(inner).__name__}: {str(inner)[:300]}'
    try:
        rows = board.end_mmio_watch()
        report['watch_rows'] = len(rows)
        (args.output / 'watch.txt').write_text('\n'.join(str(row) for row in rows))
    except Exception as error:
        report['watch_error'] = f'{type(error).__name__}: {str(error)[:300]}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({key: report.get(key) for key in ('failure', 'stopped_at', 'watch_rows', 'watch_error', 'boundary_error')}))


if __name__ == '__main__':
    main()
