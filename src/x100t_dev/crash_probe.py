# SPDX-License-Identifier: GPL-2.0-or-later
"""Control cases for the English-media host crash. No adapter. Each case reports its last step."""
import argparse
import json
from pathlib import Path

from tools.emulator.prepare.exr2 import MmioWindow

from .film_capture import shoot
from .first_start import hold, modes
from .power_cycle import start_board
from .rec_sweep import leave_menu, navigate_to_film_row


CHUNK = 2_000_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('menu', 'shots', 'both', 'both-nocapture', 'film'))
    parser.add_argument('--media', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rounds', type=int, default=10)
    parser.add_argument('--presses', type=int, default=0, help='case film: DOWN presses from PROVIA')
    parser.add_argument('--trace-from', type=int, default=-1)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes(), (source / 'packet.txt').read_text(), args.output, (source / 'card.bin').read_bytes())
    board = rec.board
    board.run(150_000_000)
    log = args.output / 'steps.log'
    trail = args.output / 'trail.json'
    original_run = board.run

    def traced_run(count):
        """Run in small chunks, keeping the latest device writes on disk in case the process dies."""
        left = count
        while left > 0:
            step = min(left, CHUNK)
            board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=50_000)
            original_run(step)
            rows = [[hex(r.address), hex(r.value), hex(r.pc), r.operation.value == 'write', r.tick] for r in board.end_mmio_watch()]
            trail.write_text(json.dumps(dict(instructions=board.instructions, rows=rows[-300:])))
            left -= step

    def note(text):
        with log.open('a') as stream:
            stream.write(f'{text} {modes(board)}\n')

    if args.case == 'film':
        rec.open_menu()
        navigate_to_film_row(rec)
        rec.tap('EXE_M')
        for _ in range(args.presses):
            rec.tap('DOWN', 0.5)
        rec.tap('EXE_M')
        leave_menu(rec)
        hold(board, 3)
        note('selected')
        shoot(rec)
        note('shot')
        rec.open_menu()
        note('menu reopened')
        leave_menu(rec)
        hold(board, 3)
        shoot(rec)
        note('second shot')
        (args.output / 'done.json').write_text(json.dumps(dict(case=args.case, presses=args.presses, modes=modes(board))))
        print('done', args.presses)
        return
    for index in range(args.rounds):
        note(f'round {index}')
        if args.case in ('menu', 'both', 'both-nocapture'):
            rec.open_menu()
            navigate_to_film_row(rec)
            if args.case != 'both-nocapture':
                rec.capture(f'r{index}')
            rec.tap('EXE_M')
            rec.tap('DOWN', 0.5)
            rec.tap('EXE_M')
            leave_menu(rec)
            hold(board, 3)
            note(f'menu {index}')
            if index == args.trace_from:
                board.run = traced_run
        if args.case in ('shots', 'both', 'both-nocapture'):
            shoot(rec)
            note(f'shot {index}')
    (args.output / 'done.json').write_text(json.dumps(dict(case=args.case, rounds=args.rounds, modes=modes(board))))
    print('done', args.case)


if __name__ == '__main__':
    main()
