# SPDX-License-Identifier: GPL-2.0-or-later
"""Select an added film with the native menu keys on a strict REC board.

Emulator only. There is no selection substitution: the adapter has no trigger, and the
native film value itself becomes the added film. A key press is the only selection input.
"""
import argparse
import json
from pathlib import Path

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles

from .film_capture import patch_scene
from .film_menu import FilmMenu
from .film_processing_mod import BUILD, Adapter
from .film_processing_run import CARD, NAND, photograph, shadow_words
from .first_start import hold, modes
from .rec_film import BANK, Rec
from .rec_sweep import leave_menu, navigate_to_film_row, select_next, uploaded
from tools.emulator.prepare.exr2 import MmioWindow

NAMES = ('ETERNA/CINEMA', 'CLASSIC Neg.', 'ETERNA BLEACH BYPASS', 'NOSTALGIC Neg.', 'REALA ACE', 'Neutral', 'ACROS', 'ACROS+Ye FILTER', 'ACROS+R FILTER', 'ACROS+G FILTER')


def choose(rec, presses, key, output, name):
    """Open the film picker, move with native keys, accept."""
    board = rec.board
    rec.open_menu()
    navigate_to_film_row(rec)
    rec.capture(f'{name}-menu')
    rec.tap('EXE_M')
    rec.capture(f'{name}-picker')
    board.begin_mmio_watch((MmioWindow(*BANK),), limit=400_000)
    for index in range(presses):
        rec.tap(key, 0.5)
    rec.capture(f'{name}-highlight')
    rec.tap('EXE_M')
    leave_menu(rec)
    hold(board, 3)
    return [row for row in board.end_mmio_watch() if row.operation.value == 'write']


def regression(rec, adapter, output):
    """All stock films by native keys with the menu adapter installed."""
    rows, known = [], set()
    for index in range(11):
        writes = select_next(rec) if index else []
        state = modes(rec.board)
        _, words = shadow_words(rec.board)
        rows.append(dict(fsim=state['fsim'], ui=state['ui'], system=state['system'], words=words,
                         uploaded=uploaded(writes), **photograph(rec, output, known)))
        (output / 'regression.json').write_text(json.dumps(dict(rows=rows, adapter=adapter.read()), indent=1))
        print(index, state['fsim'], rows[-1]['sha256'][:12], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--films', type=int, default=1)
    parser.add_argument('--presses', type=int, default=1)
    parser.add_argument('--key', default='UP')
    parser.add_argument('--scale', type=float, default=0.3)
    parser.add_argument('--no-photo', action='store_true')
    parser.add_argument('--regression', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((BUILD / 'manifest.json').read_text())
    rec = Rec(NAND.read_bytes(), args.output, card=True, capture=2, scene=patch_scene(scale=args.scale))
    board = rec.board
    CardFiles.for_board(board).retain(CardMedium.restored(CARD.read_bytes()), True, False)
    board.run(150_000_000)
    report = dict(failure=None, films=args.films)
    try:
        adapter = Adapter(board, manifest)
        adapter.install()
        films = [(14 + index, NAMES[index]) for index in range(args.films)]
        menu = FilmMenu(board, films).plan()
        report['menu_words'] = menu.install()
        if args.regression:
            regression(rec, adapter, args.output)
            return
        report['before'] = modes(board)
        _, report['provia_words'] = shadow_words(board)
        writes = choose(rec, args.presses, args.key, args.output, 'select')
        report['after'] = modes(board)
        report['uploaded'] = uploaded(writes)
        _, report['selected_words'] = shadow_words(board)
        report['adapter'] = adapter.read()
        rec.capture('selected-rec')
        if not args.no_photo:
            report['selected_photo'] = photograph(rec, args.output, set())
            report['after_photo'] = adapter.read()
            rec.capture('after-photo')
        rec.open_menu()
        navigate_to_film_row(rec)
        rec.tap('EXE_M')
        rec.capture('reopened')
        report['reopened'] = modes(board)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {error}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items()
                      if k in ('failure', 'before', 'after', 'selected_photo')}, indent=0)[:1200])
    print('menu words', len(report.get('menu_words', [])), 'failure detail', str(getattr(board, 'failure', None))[:400])


if __name__ == '__main__':
    main()
