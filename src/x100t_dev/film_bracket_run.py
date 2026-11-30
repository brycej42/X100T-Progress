# SPDX-License-Identifier: GPL-2.0-or-later
"""Film bracket through the stock release path, sampling the upload shadow per frame. Emulator only.

Needs Jake's declared empty detector result: stock starts the face detector for continuous
captures and waits for its completion. The result is unmeasured and declares an empty scene.
Run only with the local fork, whose provisional charge bank the boot depends on.
"""
import argparse
import json
import os
from pathlib import Path
import struct

from tools.emulator.prepare.exr2 import MmioWindow

from . import two_boot
from .bracket_trace import FUNCTION_RANGES
from .film_capture import patch_means
from .film_playback import save
from .film_processing_run import shadow_words
from .first_start import hold, modes
from .function_tracer import COUNT as FT_COUNT, ROWS as FT_ROWS, FunctionTracer
from .metadata_audit import maker_note
from .power_cycle import BRACKETS, BUILD, FILM_TOTAL, boot_install, film_list, start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved
from .stock_image import ROOT

DRIVE = 'DRIVE DOWN DOWN DOWN DOWN EXE_M'
MEDIA = ROOT / '.tools/x100t-dev/reports/shutdown/bracket'
SINGLE_AGAIN = 'DRIVE UP UP UP UP EXE_M'
# Unmeasured. Stock needs the result after its 0x3f51 commit: with no adapter, 400,000 and 800,000 ticks lose shots at some
# release phases, and 1,200,000 and above passed every phase tried. This value keeps a 2x margin over that bound.
FACE_RESULT_TICKS = '2400000'
STEP_SECONDS = 0.05
OPERATION_SLOT = 0x17d2358 + 0x1e800
UPLOAD_WINDOWS = (MmioWindow(0xfff19000, 0xfff1a000), MmioWindow(0xfff44000, 0xfff45000))


def release(rec, hold_seconds=0.3):
    contact(rec, S1, PRESSED)
    hold(rec.board, 2.5)
    contact(rec, S2, PRESSED)
    hold(rec.board, hold_seconds)
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)


def sample(rec, seconds):
    """Distinct shadow word sets, in the order the firmware produced them."""
    board, rows, last = rec.board, [], None
    for step in range(int(seconds / STEP_SECONDS)):
        hold(board, STEP_SECONDS)
        _, words = shadow_words(board)
        if words != last:
            rows.append(dict(step=step, ticks=modes(board)['ticks'], fsim=modes(board)['fsim'], words=words))
            last = words
    return rows


def frames(board, output, known):
    rows = []
    for item in saved(board, output):
        if item['path'] in known:
            continue
        known.add(item['path'])
        path = output / Path(item['path']).name
        tags = maker_note(path.read_bytes())
        rows.append(dict(file=path.name, sha256=item['sha256'], bytes=path.stat().st_size, tags=tags,
                         film_mode=tags.get('0x1401'), sequence=tags.get('0x1101'), patches=patch_means(path)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path, default=MEDIA)
    parser.add_argument('--adapter', choices=('boot', 'none'), default='boot')
    parser.add_argument('--trace', action='store_true')
    parser.add_argument('--drive', default=DRIVE)
    parser.add_argument('--seconds', type=float, default=45)
    parser.add_argument('--single-after', action='store_true')
    parser.add_argument('--no-face-results', action='store_true')
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--settle', type=float, default=0)
    parser.add_argument('--all-mmio', action='store_true')
    parser.add_argument('--functions', action='store_true')
    parser.add_argument('--save', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = None if args.no_face_results else 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes(), (source / 'packet.txt').read_text(), args.output,
                      (source / 'card.bin').read_bytes())
    board = rec.board
    report = dict(failure=None, adapter_mode=args.adapter, media=str(source), face_results=two_boot.face_result_profile,
                  face_result_ticks=os.environ['X100T_FACE_RESULT_TICKS'])
    directory = BUILD.with_name('build-trace') if args.trace else BUILD
    manifest = json.loads((directory / 'manifest.json').read_text())
    adapter = None
    known = set()
    try:
        if args.adapter == 'boot':
            adapter = boot_install(rec, manifest, directory, film_list(FILM_TOTAL), report)
        board.run(150_000_000)
        report['after_boot'] = modes(board)
        report['brackets'] = list(struct.unpack('<3I', bytes(board.inspect_memory(BRACKETS, 12))))
        for key in args.drive.split():
            rec.tap(key, 0.8)
        if args.settle:
            hold(board, args.settle)
        rec.capture('drive')
        _, report['words_before'] = shadow_words(board)
        tracer = None
        if args.functions:
            tracer = FunctionTracer(board, FUNCTION_RANGES)
            tracer.install()
        if args.all_mmio:
            board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=3_000_000)
        if args.watch:
            board.begin_mmio_watch(UPLOAD_WINDOWS, limit=4_000_000)
        release(rec)
        if tracer:
            tracer.arm()
        report['samples'] = sample(rec, args.seconds)
        if args.watch:
            rows = [[hex(r.address), hex(r.value), hex(r.pc), r.tick] for r in board.end_mmio_watch() if r.operation.value == 'write']
            (args.output / 'uploads.json').write_text(json.dumps(rows))
        if args.all_mmio:
            noise = {0xfffb3000, 0xfffb4000, 0xfff84000, 0xfff89000, 0xfff8a000, 0xfff91000}
            rows = [[hex(r.address), hex(r.value), hex(r.pc), r.operation.value == 'write', r.tick]
                    for r in board.end_mmio_watch() if r.address & ~0xfff not in noise]
            (args.output / 'mmio.json').write_text(json.dumps(rows))
        if tracer:
            count = int.from_bytes(bytes(board.inspect_memory(FT_COUNT, 4)), 'little')
            tracer.stop()
            rows = tracer.rows(min(count, FT_ROWS))
            (args.output / 'functions.json').write_text(json.dumps(dict(count=count, rows=[[hex(a), hex(b), hex(c), hex(d)] for a, b, c, d in rows])))
        report['operations'] = bytes(board.inspect_memory(OPERATION_SLOT, 0x218)).hex()
        report['states'] = list(struct.unpack('<128H', bytes(board.inspect_memory(0x162c0d8, 256))))
        report['frames'] = frames(board, args.output, known)
        report['after_bracket'] = modes(board)
        report['brackets_after'] = list(struct.unpack('<3I', bytes(board.inspect_memory(BRACKETS, 12))))
        _, report['words_after'] = shadow_words(board)
        rec.capture('after')
        if args.single_after:
            for key in SINGLE_AGAIN.split():
                rec.tap(key, 0.8)
            report['after_single_drive'] = modes(board)
            release(rec)
            hold(board, 16)
            report['single_after'] = frames(board, args.output, known)
        if args.save:
            save(rec, args.output)
        if adapter:
            report['adapter'] = adapter.read()
            if args.trace:
                (args.output / 'trace.json').write_text(json.dumps(adapter.trace(), indent=0))
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:500]}'
        report['failure_state'] = modes(board)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ('samples', 'frames', 'words_before', 'words_after', 'adapter')})[:900])
    print([(f['file'], f['film_mode'], f['sequence']) for f in report.get('frames', [])])


if __name__ == '__main__':
    main()
