# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare stock single and film-bracket release from S2. No adapter. Emulator only."""
import argparse
import json
import struct
from pathlib import Path

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from . import power_cycle, release_trace, two_boot
from .film_capture import patch_scene
from .entry_tracer import EntryTracer
from .function_tracer import COUNT as FT_COUNT, ROWS as FT_ROWS, FunctionTracer
from .first_start import hold, modes
from .stock_image import load
from .film_processing_run import CARD, NAND
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved


FUNCTION_RANGES = ((0x10e0000, 0x1340000),)
OPERATION_SLOTS = 0x17d2358 + 0x1e800
MEMORY = dict(slots=(OPERATION_SLOTS, 0x218 * 3), selection=(0x17c9890, 0x90), request=(0x15f4564, 0x40))
ROUTINES = dict(label=0x1136084, post=0x11364e4, snapshot=0x1147b80, output=0x114d040, select=0x11352fc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--drive', default='')
    parser.add_argument('--after', type=float, default=45)
    parser.add_argument('--window', type=float, default=0.05)
    parser.add_argument('--hold', type=float, default=0)
    parser.add_argument('--arm-delay', type=float, default=0)
    parser.add_argument('--face-results', choices=('empty',))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = args.face_results
    rec = power_cycle.start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    board.run(150_000_000)
    for key in args.drive.split():
        rec.tap(key, 0.8)
    rec.capture('drive')
    report = dict(drive=args.drive, failure=None, before=modes(board))
    functions = FunctionTracer(board, FUNCTION_RANGES)
    report['function_tracer'] = functions.install()
    trace = release_trace.Trace(board, 'x100t-111')
    try:
        trace.sample()
        trace.mark('half')
        contact(rec, S1, PRESSED)
        trace.run(2.5)
        trace.mark('full')
        board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=2_000_000)
        if not args.arm_delay:
            functions.arm()
        contact(rec, S2, PRESSED)
        if args.arm_delay:
            trace.run(args.arm_delay)
            contact(rec, S2, RELEASED)
            contact(rec, S1, RELEASED)
            functions.arm()
        trace.run(args.window)
        count = int.from_bytes(bytes(board.inspect_memory(FT_COUNT, 4)), 'little')
        functions.stop()
        rows_f = functions.rows(min(count, FT_ROWS))
        report['states'] = list(struct.unpack('<128H', bytes(board.inspect_memory(0x162c0d8, 256))))
        report['events'] = list(struct.unpack('<128H', bytes(board.inspect_memory(0x16fbc18, 256))))
        report['memory'] = {name: bytes(board.inspect_memory(at, size)).hex() for name, (at, size) in MEMORY.items()}
        (args.output / 'functions.json').write_text(json.dumps(dict(count=count, rows=[[hex(a), hex(b), hex(c), hex(d)] for a, b, c, d in rows_f])))
        trace.run(max(0.01, 0.3 - args.window))
        rows = board.end_mmio_watch()
        noise = {0xfffb3000, 0xfffb4000, 0xfff84000, 0xfff89000, 0xfff8a000, 0xfff91000}
        keep = [dict(a=hex(r.address), v=hex(r.value), pc=hex(r.pc), w=r.operation.value == 'write', t=r.tick)
                for r in rows if r.address & ~0xfff not in noise]
        (args.output / 'mmio.json').write_text(json.dumps(keep))
        trace.watch()
        if args.hold:
            trace.mark('held')
            trace.run(args.hold)
        contact(rec, S2, RELEASED)
        contact(rec, S1, RELEASED)
        trace.mark('released')
        trace.run(1.5)
        trace.unwatch()
        trace.mark('after')
        trace.run(args.after)
        rec.capture('end')
    except Exception as error:
        from .playback_probe import refusal
        report['failure'] = refusal(board, error)
    report['after'] = modes(board)
    report['photos'] = [dict(file=Path(p['path']).name, sha256=p['sha256']) for p in saved(board, args.output)]
    trace.save(args.output / 'trace.json')
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps(report)[:700])


if __name__ == '__main__':
    main()
