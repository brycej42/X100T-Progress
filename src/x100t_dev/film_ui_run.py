# SPDX-License-Identifier: GPL-2.0-or-later
"""Walk the native film pickers with real keys and capture what stock draws. Emulator only."""
import argparse
import json
from pathlib import Path

from . import film_assets
from .film_processing_mod import BUILD
from .first_start import hold, modes
from .power_cycle import FILM_TOTAL, boot_install, film_list, start_board
from .rec_sweep import leave_menu, navigate_to_film_row
from .stock_image import ROOT

MEDIA = ROOT / '.tools/x100t-dev/reports/persist/media-original'
ROWS = 20
STOCK_ROWS = 11


def walk_picker(rec, prefix, rows):
    """DOWN through every row, capturing the highlight on each."""
    seen = []
    for index in range(rows):
        rec.capture(f'{prefix}-{index:02d}')
        seen.append(modes(rec.board)['ui'])
        rec.tap('DOWN', 0.6)
    return seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path, default=MEDIA)
    parser.add_argument('--select', type=int, default=6, help='DOWN presses before OK')
    parser.add_argument('--stock', action='store_true', help='control: no adapter, 11 rows')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes(), (source / 'packet.txt').read_text(), args.output,
                      (source / 'card.bin').read_bytes())
    board = rec.board
    report = dict(failure=None)
    manifest = json.loads((BUILD / 'manifest.json').read_text())
    try:
        if not args.stock:
            boot_install(rec, manifest, BUILD, film_list(FILM_TOTAL), report)
            report['assets'] = film_assets.manifest(film_assets.load())
        board.run(150_000_000)
        rec.capture('rec')
        rec.open_menu()
        navigate_to_film_row(rec)
        rec.capture('menu')
        rec.tap('EXE_M')
        walk_picker(rec, 'picker', STOCK_ROWS if args.stock else ROWS)
        report['after_walk'] = modes(board)
        for _ in range(args.select):
            rec.tap('DOWN', 0.6)
        rec.capture('selected-highlight')
        rec.tap('EXE_M')
        rec.capture('selected-menu')
        leave_menu(rec)
        hold(board, 3)
        report['after_select'] = modes(board)
        rec.capture('selected-rec')
    except Exception as error:
        from .playback_probe import refusal
        report['failure'] = refusal(board, error)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k in ('failure', 'after_walk', 'after_select')})[:700])


if __name__ == '__main__':
    main()
