# SPDX-License-Identifier: GPL-2.0-or-later
"""All stock films in UI 3 / system 1 with a stock-formatted card, then the shutter.

Emulator only. Strict, native keys. Starts from media stock code wrote: NAND and
MCU packet from two_boot.py, card from card_format.py. A refusal from unmodeled
hardware is recorded as the result.
"""
import argparse
import hashlib
import json
from pathlib import Path

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from .card_format import cursor
from .first_start import hold, modes
from .rec_film import BANK, FILM_ROW, Rec

FILMS = 11
PLANE = 'main'


def navigate_to_film_row(rec):
    for _ in range(16):
        row = cursor(rec)
        if row == FILM_ROW:
            return
        rec.tap('DOWN' if row < FILM_ROW else 'UP', 0.5)
    raise RuntimeError('Film row not reached')


def leave_menu(rec):
    for _ in range(4):
        if not rec.board.inspect_memory(rec.menu_active, 1)[0]:
            return
        rec.tap('DISP_B')
    raise RuntimeError('Stock menu did not close')


def select_next(rec):
    board = rec.board
    rec.open_menu()
    navigate_to_film_row(rec)
    board.begin_mmio_watch((MmioWindow(*BANK),), limit=400_000)
    rec.tap('EXE_M')
    rec.tap('DOWN')
    rec.tap('EXE_M')
    leave_menu(rec)
    hold(board, 3)
    return [row for row in board.end_mmio_watch() if row.operation.value == 'write']


def uploaded(writes):
    return {hex(row.address - BANK[0]): hex(row.value) for row in writes}


def shutter(rec, output):
    """Half then full press. Returns what happened, including a refusal."""
    board, card = rec.board, CardFiles.for_board(rec.board)
    before = card.state()['revision']
    result = dict(before=modes(board), failure=None)
    try:
        rec.keys.set_key('S1', True)
        hold(board, 1.5)
        rec.capture('shutter-half')
        result['half'] = modes(board)
        rec.keys.set_key('S2', True)
        hold(board, 0.5)
        rec.keys.set_key('S2', False)
        rec.keys.set_key('S1', False)
        hold(board, 15)
        result['after'] = modes(board)
        rec.capture('shutter-after')
    except Exception as error:
        result['failure'] = f'{type(error).__name__}: {error}'
        result['failure_detail'] = str(getattr(board, 'failure', None))
    state = card.state()
    result.update(revision_before=before, revision_after=state['revision'], tree=str(card.tree().get('entries'))[:600])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nand', type=Path, required=True)
    parser.add_argument('--card', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = Rec(args.nand.read_bytes(), args.output, card=True)
    CardFiles.for_board(rec.board).retain(CardMedium.restored(args.card.read_bytes()), True, False)
    report = dict(firmware='x100t-111', mode='strict', rows=[], failure=None)
    try:
        rec.board.run(150_000_000)
        report['rows'].append(dict(rec.capture('film-00'), picker_index=0, uploaded={}))
        for index in range(1, FILMS):
            writes = select_next(rec)
            row = dict(rec.capture(f'film-{index:02d}'), picker_index=index, uploaded=uploaded(writes),
                       upload_pcs=sorted({hex(item.pc) for item in writes}))
            report['rows'].append(row)
            print(index, row['ui'], row['system'], row['fsim'], len(row['uploaded']), flush=True)
            (args.output / 'rec-sweep.json').write_text(json.dumps(report, indent=1))
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {error}'
        print('FAILED', report['failure'][:300], flush=True)
    report['shutter'] = shutter(rec, args.output)
    print(json.dumps({key: value for key, value in report['shutter'].items()})[:900], flush=True)
    (args.output / 'rec-sweep.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
