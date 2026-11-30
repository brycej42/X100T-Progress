# SPDX-License-Identifier: GPL-2.0-or-later
"""Idle in REC until stock auto power-off acts. Emulator only; a refusal is the result."""
import argparse
import json
from dataclasses import replace
from pathlib import Path

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from . import rec_film, two_boot
from .bus1_profile import with_mode9
from .film_capture import patch_scene
from .film_processing_run import CARD, NAND
from .first_start import hold, modes

BUS1 = (0xfff85000, 0xfff85100)
real_second_boot = two_boot.second_boot


def second_boot(packet, nand, profile, scene=None, card=False, capture=0):
    return real_second_boot(packet, nand, with_mode9(profile), scene, card, capture)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seconds', type=int, default=420)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec_film.second_boot = second_boot
    rec = rec_film.Rec(NAND.read_bytes(), args.output, card=True, capture=2, scene=patch_scene(scale=0.3))
    board = rec.board
    CardFiles.for_board(board).retain(CardMedium.restored(CARD.read_bytes()), True, False)
    board.run(150_000_000)
    report = dict(failure=None, modes=[])
    board.begin_mmio_watch((MmioWindow(*BUS1),), limit=200_000)
    try:
        for second in range(args.seconds):
            hold(board, 1)
            row = modes(board)
            if not report['modes'] or report['modes'][-1][2:] != [row['ui'], row['system']]:
                report['modes'].append([second, row['instructions'], row['ui'], row['system']])
                print(report['modes'][-1], flush=True)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:500]}'
        try:
            boundary = board.execution_boundary()
            report['boundary'] = str(boundary)[:1500]
            registers = boundary[3][0]
            report['registers'] = [hex(v) for v in registers]
        except Exception as inner:
            report['boundary_error'] = str(inner)
        try:
            import struct
            boundary = board.execution_boundary()
            sp = boundary[3][0][1]
            raw = bytes(board.inspect_memory(sp, 2048))
            stack = struct.unpack('<512I', raw)
            returns = []
            for index, word in enumerate(stack):
                if 0x8a0400 <= word < 0x1d00000 and word % 4 == 0:
                    previous = int.from_bytes(bytes(board.inspect_memory(word - 4, 4)), 'little')
                    if previous >> 24 == 0xeb or previous & 0x0ffffff0 == 0x012fff30:
                        returns.append([hex(sp + index * 4), hex(word)])
            report['stack_returns'] = returns
            (args.output / 'stack.bin').write_bytes(raw)
        except Exception as inner:
            report['stack_error'] = str(inner)
    rows = board.end_mmio_watch() if report['failure'] is None else []
    report['final'] = modes(board)
    report['bus_stack'] = None
    report['bus_rows'] = len(rows)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: report[k] for k in ('failure', 'final', 'bus_rows')})[:900])


if __name__ == '__main__':
    main()
