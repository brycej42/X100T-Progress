# SPDX-License-Identifier: GPL-2.0-or-later
"""Format a blank emulated SD card with the stock SET-UP FORMAT item, in real REC.

Follows tools/bringup/owner_setup.format_card's key route, driven by stock menu
state and the media revision. Emulator only.
"""
import argparse
import json
from pathlib import Path

from tools.emulator.prepare.card import CardFiles

from .first_start import hold, modes
from .rec_film import Rec

MAX_ROWS = 128


def cursor(rec):
    address = rec.document['facts']['menu_cursor']['value']
    return rec.board.inspect_memory(address, 1)[0]


def to_format_row(rec):
    rec.open_menu()
    for key in ('LEFT', 'UP', 'RIGHT'):
        rec.tap(key)
    previous = cursor(rec)
    for _ in range(MAX_ROWS):
        rec.tap('DOWN', 0.5)
        current = cursor(rec)
        if current < previous:
            rec.tap('UP', 0.5)
            return previous
        previous = current
    raise RuntimeError('FORMAT row not found')


def format_card(rec):
    card = CardFiles.for_board(rec.board)
    initial = card.state()
    rec.tap('EXE_M', 1.0)
    rec.capture('format-confirm')
    rec.tap('UP', 1.0)
    rec.capture('format-ok')
    rec.tap('EXE_M', 1.0)
    for _ in range(60):
        hold(rec.board, 1.0)
        state = card.state()
        if not state['busy'] and state['revision'] > initial['revision']:
            break
    hold(rec.board, 3)
    return initial, card.state(), card.tree()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nand', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = Rec(args.nand.read_bytes(), args.output, card=True)
    rec.board.run(150_000_000)
    report = dict(start=rec.capture('card-start'), failure=None)
    print(modes(rec.board), CardFiles.for_board(rec.board).state(), flush=True)
    try:
        report['format_row'] = to_format_row(rec)
        rec.capture('format-row')
        initial, final, tree = format_card(rec)
        report.update(initial=initial, final=final, tree=tree)
        print('initial', initial, '\nfinal', final, '\ntree', str(tree)[:400], flush=True)
        report['end'] = rec.capture('formatted')
        (args.output / 'card.bin').write_bytes(CardFiles.for_board(rec.board).medium().to_bytes())
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {error}'
        print('FAILED', report['failure'][:300], flush=True)
    (args.output / 'card-format.json').write_text(json.dumps(report, indent=1, default=str))
    print(modes(rec.board))


if __name__ == '__main__':
    main()
