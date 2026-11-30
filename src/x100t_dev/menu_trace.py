# SPDX-License-Identifier: GPL-2.0-or-later
"""Trace which stock routines run when a native menu choice is confirmed. Emulator only."""
import argparse
import collections
import json
from pathlib import Path

from .film_processing_run import CARD
from .first_start import hold, modes
from .function_tracer import COUNT, ROWS, FunctionTracer
from .power_cycle import start_board
from .still_effects import u32

MEDIA = Path('reports/film-ui/lang/english3')
RANGES = ((0x8a0400, 0x8b8000), (0x1040000, 0x10a0000), (0xf40000, 0xf70000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = start_board((MEDIA / 'nand.bin').read_bytes(), (MEDIA / 'packet.txt').read_text(), args.output, (MEDIA / 'card.bin').read_bytes())
    board = rec.board
    board.run(150_000_000)
    rec.open_menu()
    for key in 'LEFT DOWN RIGHT DOWN DOWN DOWN DOWN DOWN EXE_M'.split():
        rec.tap(key, 0.8)
    rec.capture('popup')
    tracer = FunctionTracer(board, RANGES)
    report = dict(hooks=tracer.install())
    print(report, flush=True)
    rec.tap('DOWN', 0.5)
    down = 0
    tracer.arm()
    rec.tap('EXE_M', 0.25)
    count = min(u32(board, COUNT), ROWS)
    tracer.stop()
    rows = tracer.rows(count)
    report.update(down=down, count=count)
    summary = collections.Counter()
    settings = []
    for index, (entry, r0, r1, caller) in enumerate(rows):
        summary[hex(entry)] += 1
        if r0 == 0x16e or r1 == 0x16e:
            settings.append([index, hex(entry), hex(r0), hex(r1), hex(caller)])
    report['settings'] = settings[:400]
    report['top'] = summary.most_common(40)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(report['down'], report['count'], len(settings))
    seen = collections.Counter((row[1], row[2], row[3]) for row in settings)
    for key, value in seen.most_common(40):
        print(key, value)
    print(modes(board))


if __name__ == '__main__':
    main()
