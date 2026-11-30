# SPDX-License-Identifier: GPL-2.0-or-later
"""Trace stock's ISO menu on an unmodified boot, with r0 to r3 and lr at each entry. Emulator only, investigation only.

Entry branches go to thunks in scratch emulated RAM, as entry_tracer does. Nothing else is patched: no adapter, no effects.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess

import numpy as np

from .entry_tracer import independent
from .film_processing_mod import LLVM
from .first_start import hold
from .power_cycle import start_board
from .stock_image import ROOT, load
from .still_effects import to_row, u32

MEDIA = Path('reports/film-ui/lang/english3')
CODE = 0x580000
COUNT = 0x58fff0
RING = 0x590000
ROWS = 0x2000
ROW_BYTES = 32
# The ring must stay in scratch: 0x600000 and above is live stock memory.
assert RING + ROWS * ROW_BYTES <= 0x5f0000
WORK = ROOT / '.tools/x100t-dev/reports/iso-trace/build' / str(os.getpid())


def source(entries):
    lines = ['.syntax unified', '.arm', '.text']
    for index, (_, _, word) in enumerate(entries):
        lines += [f't{index}:', 'push {r4, r5}', f'movw r4, #:lower16:{COUNT}', f'movt r4, #:upper16:{COUNT}', 'ldr r5, [r4]',
                  'add r5, r5, #1', 'str r5, [r4]', 'sub r5, r5, #1', f'movw r4, #{ROWS - 1}', 'and r5, r5, r4',
                  f'movw r4, #:lower16:{RING}', f'movt r4, #:upper16:{RING}', 'add r4, r4, r5, lsl #5',
                  f'movw r5, #{index}', 'str r5, [r4]', 'str r0, [r4, #4]', 'str r1, [r4, #8]', 'str r2, [r4, #12]', 'str r3, [r4, #16]', 'str lr, [r4, #20]',
                  'pop {r4, r5}', f'.word {word:#x}', f'b back{index}', f'.global t{index}']
    lines += [f'.global back{index}' for index in range(len(entries))]
    return '\n'.join(lines) + '\n'


def build(entries):
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'tracer.S').write_text(source(entries))
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    run(LLVM / 'clang.exe', '--target=armv7a-none-eabi', '-marm', '-c', WORK / 'tracer.S', '-o', WORK / 'tracer.o')
    script = WORK / 'tracer.ld'
    script.write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text) }} }}\n')
    defs = [f'--defsym=back{i}={entry + 4:#x}' for i, (_, entry, _) in enumerate(entries)]
    run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', script, *defs, '-o', WORK / 'tracer.elf', WORK / 'tracer.o')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'tracer.elf', WORK / 'tracer.bin')
    symbols = {}
    for line in run(LLVM / 'llvm-nm.exe', WORK / 'tracer.elf').stdout.splitlines():
        parts = line.split()
        if len(parts) == 3:
            symbols[parts[2]] = int(parts[0], 16)
    return (WORK / 'tracer.bin').read_bytes(), symbols


class Tracer:
    def __init__(self, board, routines):
        self.board = board
        image = load('x100t-111')
        self.entries = []
        for name, entry in routines.items():
            word = image.u32(entry)
            if not independent(word):
                raise ValueError(f'{name}: first word {word:#x} is not relocatable')
            self.entries.append((name, entry, word))

    def install(self):
        data, symbols = build(self.entries)
        board = self.board
        if any(bytes(board.inspect_memory(CODE, len(data)))):
            raise ValueError('Tracer area is not empty')
        board.write_memory(CODE, data)
        for index, (name, entry, word) in enumerate(self.entries):
            if int.from_bytes(bytes(board.inspect_memory(entry, 4)), 'little') != word:
                raise ValueError(f'{name}: entry differs from stock')
            delta = symbols[f't{index}'] - (entry + 8)
            board.write_memory(entry, struct.pack('<I', 0xea000000 | ((delta >> 2) & 0xffffff)))

    def count(self):
        return u32(self.board, COUNT)

    def rows(self, first, last):
        out = []
        for position in range(first, min(last, first + ROWS)):
            raw = bytes(self.board.inspect_memory(RING + (position % ROWS) * 32, 24))
            index, r0, r1, r2, r3, lr = struct.unpack('<6I', raw)
            out.append(dict(name=self.entries[index][0], r0=hex(r0), r1=hex(r1), r2=hex(r2), r3=hex(r3), lr=hex(lr)))
        return out


ROUTINES = dict(apply_setting=0x10810bc, save_iso=0x91530c, apply_iso_limits=0x90c8bc, input_set_iso=0x901368, reconcile=0x9136d0,
                setter=0x8a090c, set_current=0x8b4560, profile_write=0x8a9bb8, apply_current=0x107de90, profile_copy=0x8b46ec, apply_dr=0x90cc04,
                input_set_dr=0x9033bc)
# The input block's ISO word, from ui_input_set_iso; filled in when known.
WATCH = dict(iso=0xca2788, iso_limit=0xca2d68, slow_limit=0xca27b0, record_mode=0xca2704, dr=0xca2790)


def snapshot(board):
    return {name: u32(board, at) for name, at in WATCH.items()}


def find_row(rec, row):
    """Move to a cursor row, or report that stock will not stop on it."""
    try:
        to_row(rec, row)
        return True
    except RuntimeError:
        return False


def enter_iso(rec):
    rec.open_menu()
    rec.tap('LEFT', 0.8)
    to_row(rec, 0)
    rec.tap('RIGHT', 0.8)
    to_row(rec, 1)


def sweep(rec, tracer, board, output):
    """Every cursor position of stock's ISO popup: what it applies, and the words it leaves."""
    from .card_format import cursor
    rows = []
    rec.tap('EXE_M', 0.8)
    for position in list(range(18, -1, -1)) + [19, 21, 22, 23]:
        first = tracer.count()
        reached = find_row(rec, position)
        hold(board, 0.3)
        name = f'sweep-{position:02d}'
        rec.capture(name)
        trace = tracer.rows(first, tracer.count())
        applied = [row for row in trace if row['name'] in ('apply_setting', 'input_set_iso') or (row['name'] == 'profile_write' and row['r0'] == '0x1d0')]
        rows.append(dict(position=position, reached=reached, cursor=cursor(rec), words=snapshot(board), applied=applied[-4:]))
        print(position, reached, cursor(rec), snapshot(board)['iso'], flush=True)
    rec.tap('DISP_B', 0.8)
    (output / 'sweep.json').write_text(json.dumps(rows, indent=1))


def dynamic_range(rec, tracer, board, output):
    """ISO 1600 and DR400 by stock's menus, then each ISO down the list: what stock does with a DR it no longer allows."""
    report = []

    def note(name):
        hold(board, 0.5)
        rec.capture(name)
        report.append(dict(name=name, words=snapshot(board)))
        print(name, report[-1]['words']['iso'], report[-1]['words']['dr'], flush=True)

    rec.tap('EXE_M', 0.8)
    to_row(rec, 9)
    rec.tap('EXE_M', 0.8)
    note('iso1600')
    to_row(rec, 4)
    rec.tap('EXE_M', 0.8)
    note('dr-popup-1600')
    to_row(rec, 3)
    rec.tap('EXE_M', 0.8)
    note('dr400')
    to_row(rec, 1)
    rec.tap('EXE_M', 0.8)
    first = tracer.count()
    for row in (10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 18):
        reached = find_row(rec, row)
        note(f'iso-row-{row}-{reached}')
    trace = tracer.rows(first, tracer.count())
    rec.tap('EXE_M', 0.8)
    note('iso200-confirmed')
    to_row(rec, 4)
    note('menu-after')
    rec.tap('EXE_M', 0.8)
    note('dr-popup-after')
    rec.tap('DISP_B', 0.8)
    to_row(rec, 1)
    rec.tap('EXE_M', 0.8)
    to_row(rec, 9)
    rec.tap('EXE_M', 0.8)
    note('back-to-1600')
    (output / 'dr.json').write_text(json.dumps(dict(report=report, trace=[row for row in trace if row['name'] != 'available']), indent=1))


BLOCK, BLOCK_BYTES = 0xc8c0e0, 0x1354
SNAPSHOT = 0xc93578


def block_changes(before, after):
    return [(hex(i), before[i], after[i]) for i in range(len(before)) if before[i] != after[i]]


def field(rec, tracer, board, output):
    """Where stock's settings block holds ISO, DR and white balance shift, and whether its snapshot covers them."""
    read = lambda: bytes(board.inspect_memory(BLOCK, BLOCK_BYTES))
    report = {}

    def step(name, action):
        before = read()
        action()
        hold(board, 0.6)
        report[name] = block_changes(before, read())[:24]
        print(name, report[name], flush=True)

    def iso(row):
        rec.tap('EXE_M', 0.8)
        to_row(rec, row)
        rec.tap('EXE_M', 0.8)

    step('iso-250', lambda: iso(17))
    step('iso-320', lambda: iso(16))
    step('iso-1600', lambda: iso(9))
    to_row(rec, 4)
    rec.tap('EXE_M', 0.8)
    step('dr-200', lambda: (to_row(rec, 2), rec.tap('EXE_M', 0.8)))
    to_row(rec, 1)
    rec.tap('EXE_M', 0.8)
    before = bytes(board.inspect_memory(SNAPSHOT, BLOCK_BYTES))
    to_row(rec, 12)
    report['snapshot-equals-block-during-popup-bytes-differing'] = sum(a != b for a, b in zip(before, read()))
    rec.tap('DISP_B', 0.8)
    hold(board, 0.6)
    report['after-cancel-block-vs-snapshot'] = sum(a != b for a, b in zip(bytes(board.inspect_memory(SNAPSHOT, BLOCK_BYTES)), read()))
    rec.tap('DISP_B', 0.8)
    rec.tap('DISP_B', 0.8)
    for _ in range(3):
        rec.tap('DISP_B', 0.8)
    rec.tap('RIGHT', 1.0)
    rec.capture('wb-screen')

    def shift():
        rec.tap('EXE_M', 1.0)
        rec.tap('RIGHT', 0.8)
        rec.tap('RIGHT', 0.8)
        rec.tap('EXE_M', 1.0)

    step('wb-shift-auto-red-2', shift)
    rec.capture('after-shift')
    (output / 'field.json').write_text(json.dumps(report, indent=1))


WINDOWS = ((0xc00000, 0x200000), (0x1500000, 0x100000))


def ram(board):
    return [bytes(board.inspect_memory(start, size)) for start, size in WINDOWS]


def ram_changes(first, second):
    out = []
    for (start, _), a, b in zip(WINDOWS, first, second):
        left = np.frombuffer(a, dtype=np.uint8)
        right = np.frombuffer(b, dtype=np.uint8)
        for index in np.flatnonzero(left != right)[:400]:
            out.append((hex(start + int(index)), int(left[index]), int(right[index])))
    return out


def cancel(rec, tracer, board, output):
    """How stock's ISO popup puts ISO back on BACK, and where the profile holds it."""
    report = {}

    def choose(row):
        rec.tap('EXE_M', 0.8)
        to_row(rec, row)
        rec.tap('EXE_M', 0.8)
        hold(board, 0.5)

    choose(16)
    one = ram(board)
    choose(15)
    two = ram(board)
    report['code_13_to_14'] = [row for row in ram_changes(one, two) if (row[1], row[2]) == (13, 14)]
    print('profile candidates', report['code_13_to_14'][:20], flush=True)
    rec.tap('EXE_M', 0.8)
    hold(board, 0.5)
    opened = ram(board)
    first = tracer.count()
    to_row(rec, 14)
    hold(board, 0.5)
    moved = ram(board)
    report['move'] = tracer.rows(first, tracer.count())
    report['move_changes'] = [row for row in ram_changes(opened, moved) if (row[1], row[2]) == (14, 15)]
    live, shadow = 0xc97bbf, 0xc992cf
    byte = lambda at: board.inspect_memory(at, 1)[0]
    report['before_back'] = dict(live=byte(live), shadow=byte(shadow))
    rec.keys.set_key('DISP_B', True)
    hits, polls, first = [], [], tracer.count()
    for step in range(60):
        hold(board, 0.02)
        if step == 8:
            rec.keys.set_key('DISP_B', False)
        last = tracer.count()
        rows = tracer.rows(max(first, last - ROWS + 1), last)
        first = last
        polls.append((step, byte(live), byte(shadow), len(rows)))
        for row in rows:
            target, source = int(row['r0'], 16), int(row['r1'], 16)
            if row['name'] != 'copy' or 0xc96000 <= target < 0xc9b000 or 0xc96000 <= source < 0xc9b000:
                if row['name'] != 'setter' and row['name'] != 'set_current' and row['name'] != 'profile_write' or row['r0'] == '0x1d0':
                    hits.append((step, row))
        if byte(live) == report['before_back']['shadow'] and step > 12:
            break
    report['back_hits'] = hits[:200]
    report['back_polls'] = polls
    first = tracer.count()
    hold(board, 0.8)
    cancelled = ram(board)
    rows = tracer.rows(first, tracer.count())
    report['cancel'] = rows
    report['cancel_changes'] = [row for row in ram_changes(moved, cancelled) if (row[1], row[2]) == (15, 14)]
    report['words'] = snapshot(board)
    (output / 'cancel.json').write_text(json.dumps(report, indent=1))
    print('cancel rows', len(rows), report['words'], flush=True)


def registers(rec, board, output, row):
    """Every register written through one shot on unmodified stock, at one ISO row."""
    from tools.emulator.prepare.exr2 import MmioWindow
    from .rec_sweep import leave_menu
    from .still_effects import Meter, shot
    rec.tap('EXE_M', 0.8)
    to_row(rec, row)
    rec.tap('EXE_M', 0.8)
    leave_menu(rec)
    hold(board, 1)
    meter = Meter(board)
    board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=8_000_000)
    failure = None
    try:
        shot(rec, meter, 14, 0, None)
    except Exception as error:
        failure = f'{type(error).__name__}: {str(error)[:200]}'
    seen = {}
    for item in board.end_mmio_watch():
        if item.operation.value == 'write':
            seen.setdefault(item.address, {}).setdefault(item.value, 0)
            seen[item.address][item.value] += 1
    (output / 'writes.json').write_text(json.dumps(dict(failure=failure, words=snapshot(board), writes={hex(key): {hex(value): count for value, count in sorted(values.items())[:64]} for key, values in sorted(seen.items())})))
    print(failure, len(seen), flush=True)


def film_registers(rec, board, output, steps):
    """Unmodified stock: move the film picker down a number of rows, then every register written through one shot."""
    from tools.emulator.prepare.exr2 import MmioWindow
    from .first_start import modes
    from .rec_sweep import leave_menu
    from .still_effects import Meter, shot
    to_row(rec, 5)
    rec.tap('EXE_M', 0.8)
    for _ in range(steps):
        rec.tap('DOWN', 0.5)
    rec.tap('EXE_M', 0.8)
    rec.capture('film-menu')
    leave_menu(rec)
    hold(board, 1.5)
    film = modes(board)['fsim']
    meter = Meter(board)
    board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=8_000_000)
    failure = None
    try:
        shot(rec, meter, 14, 0, None)
    except Exception as error:
        failure = f'{type(error).__name__}: {str(error)[:200]}'
    seen = {}
    for item in board.end_mmio_watch():
        if item.operation.value == 'write':
            seen.setdefault(item.address, {}).setdefault(item.value, 0)
            seen[item.address][item.value] += 1
    (output / 'writes.json').write_text(json.dumps(dict(failure=failure, film=film, steps=steps, words=snapshot(board), writes={hex(key): {hex(value): count for value, count in sorted(values.items())[:64]} for key, values in sorted(seen.items())})))
    print('film', film, failure, len(seen), flush=True)


AUTO_WORDS = dict(iso=0xca2788, iso_limit=0xca2d68, slow_limit=0xca27b0)


def auto(rec, tracer, board, output, script):
    """Unmodified stock: walk into an AUTO row of the ISO popup with a key script, logging what each key applies."""
    from .card_format import cursor
    report = []
    for index, key in enumerate(script.split()):
        first = tracer.count()
        if key.startswith('ROW'):
            reached = find_row(rec, int(key[3:]))
        else:
            rec.tap(key, 0.8)
            reached = True
        hold(board, 0.4)
        rec.capture(f'auto-{index:02d}-{key}')
        rows = [row for row in tracer.rows(first, tracer.count()) if row['name'] not in ('available', 'profile_write', 'set_current')
                and not (row['name'] == 'setter' and row['r0'] in ('0x266', '0x265', '0x337', '0x338', '0x296', '0x297'))]
        report.append(dict(index=index, key=key, reached=reached, cursor=cursor(rec), words={k: u32(board, v) for k, v in AUTO_WORDS.items()}, calls=rows[:60]))
        print(index, key, reached, cursor(rec), report[-1]['words'], [(r['name'], r['r0'], r['r1']) for r in rows if r['name'] != 'setter'][:6], [(r['r0'], r['r1']) for r in rows if r['name'] == 'setter'][:8], flush=True)
    (output / 'auto.json').write_text(json.dumps(report, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rows', default='9', help='ISO popup rows to choose in turn')
    parser.add_argument('--media', type=Path, default=MEDIA)
    parser.add_argument('--mode', default='trace', choices=('trace', 'sweep', 'dr', 'field', 'cancel', 'registers', 'film', 'auto'))
    parser.add_argument('--available', action='store_true', help='also log availability queries; short runs only')
    parser.add_argument('--script', default='', help='auto mode: keys and ROW<n>')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = start_board((args.media / 'nand.bin').read_bytes(), (args.media / 'packet.txt').read_text(), args.output, (args.media / 'card.bin').read_bytes())
    board = rec.board
    board.run(150_000_000)
    enter_iso(rec)
    routines = dict(ROUTINES, available=0x8a1b9c) if args.available else dict(ROUTINES)
    if args.mode == 'auto':
        routines.update(auto_base=0x914c84, auto_max=0x914d2c, auto_shutter=0x914dd4, auto_base_read=0x914c24)
    if args.mode == 'cancel':
        routines.update(copy=0x4352c, context=0x107e670, restore=0x107e634, kind=0x107f5c0, base_store=0x107df0c, apply_mode=0x107f4a4)
    tracer = Tracer(board, routines)
    tracer.install()
    if args.mode == 'sweep':
        sweep(rec, tracer, board, args.output)
        return
    if args.mode == 'cancel':
        cancel(rec, tracer, board, args.output)
        return
    if args.mode == 'auto':
        auto(rec, tracer, board, args.output, args.script)
        return
    if args.mode == 'film':
        film_registers(rec, board, args.output, int(args.rows))
        return
    if args.mode == 'registers':
        registers(rec, board, args.output, int(args.rows))
        return
    if args.mode == 'field':
        field(rec, tracer, board, args.output)
        return
    if args.mode == 'dr':
        dynamic_range(rec, tracer, board, args.output)
        return
    report = dict(stages=[])

    def stage(name, action):
        first = tracer.count()
        before = snapshot(board)
        action()
        hold(board, 0.6)
        last = tracer.count()
        rows = tracer.rows(first, last)
        report['stages'].append(dict(name=name, rows=len(rows), before=before, after=snapshot(board), trace=rows))
        rec.capture(name)
        print(name, len(rows), flush=True)

    for row in (int(value) for value in args.rows.split(',')):
        stage(f'open-{row}', lambda: rec.tap('EXE_M', 0.8))
        stage(f'move-{row}', lambda: to_row(rec, row))
        stage(f'confirm-{row}', lambda: rec.tap('EXE_M', 0.8))
    stage('open-cancel', lambda: rec.tap('EXE_M', 0.8))
    stage('move-cancel', lambda: to_row(rec, 3))
    stage('cancel', lambda: rec.tap('DISP_B', 0.8))
    (args.output / 'trace.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
