# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock playback, starting from a stock photo on the virtual card. Emulator only.

A refusal is the result: the run records the MMIO message, registers, return addresses on
the stack and the last modes. --charge uses the fork profile (run with fork_env.sh).
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from . import rec_film, two_boot
from .bus1_profile import with_mode9
from .film_capture import patch_means, patch_scene, shoot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .rec_film import Rec
from .shutter_probe import saved


def stack_returns(board):
    sp = board.execution_boundary()[3][0][1]
    raw = bytes(board.inspect_memory(sp, 2048))
    rows = []
    for index, word in enumerate(struct.unpack('<512I', raw)):
        if 0x8a0400 <= word < 0x1d00000 and word % 4 == 0:
            previous = int.from_bytes(bytes(board.inspect_memory(word - 4, 4)), 'little')
            if previous >> 24 == 0xeb or previous & 0x0ffffff0 == 0x012fff30:
                rows.append(hex(word))
    return rows


def refusal(board, error):
    row = dict(message=str(error)[:400], state=modes(board))
    try:
        boundary = board.execution_boundary()
        row['pcs'] = [[hex(v) for v in core[:2]] for core in boundary[3]]
        row['returns'] = stack_returns(board)
    except Exception as inner:
        row['trace_error'] = str(inner)[:200]
    return row


def use_profile(kind):
    real = two_boot.second_boot
    if kind == 'stock':
        rec_film.second_boot = real
    elif kind == 'mode9':
        rec_film.second_boot = lambda p, n, profile, s=None, c=False, k=0: real(p, n, with_mode9(profile), s, c, k)
    else:
        from .power_cycle import second_boot
        rec_film.second_boot = second_boot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--profile', choices=('stock', 'mode9', 'charge'), default='stock')
    parser.add_argument('--keys', default='K_PLAY')
    parser.add_argument('--settle', type=float, default=4.0)
    parser.add_argument('--watch', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    use_profile(args.profile)
    rec = Rec(NAND.read_bytes(), args.output, card=True, capture=2, scene=patch_scene(scale=0.3))
    board = rec.board
    CardFiles.for_board(board).retain(CardMedium.restored(CARD.read_bytes()), True, False)
    board.run(150_000_000)
    report = dict(profile=args.profile, failure=None, rows=[])
    try:
        shoot(rec)
        report['photos'] = [Path(p['path']).name for p in saved(board, args.output)]
        if args.watch:
            board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffff00),), limit=3_000_000)
        for index, key in enumerate(args.keys.split()):
            rec.tap(key, args.settle)
            row = {k: v for k, v in rec.capture(f'k{index:02d}-{key}').items() if k in ('ui', 'system', 'fsim')}
            report['rows'].append(dict(key=key, **row))
            print(report['rows'][-1], flush=True)
        if args.watch:
            rows = board.end_mmio_watch()
            pages, pcs = Counter(), Counter()
            for row in rows:
                pages[hex(row.address & ~0xfff)] += 1
                pcs[(hex(row.address & ~0xfff), hex(row.pc))] += 1
            report['mmio_total'] = len(rows)
            report['mmio_pages'] = pages.most_common(30)
            report['mmio_pcs'] = [[k[0], k[1], v] for k, v in pcs.most_common(40)]
    except Exception as error:
        report['failure'] = refusal(board, error)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=0)[:1500])


if __name__ == '__main__':
    main()
