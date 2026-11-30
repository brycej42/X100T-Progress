# SPDX-License-Identifier: GPL-2.0-or-later
"""Log every call into stock's cache routine through a shot: caller, address, size and operation.

Stubs in emulated RAM record the call, then run stock's instruction. Stock cache routines execute
as usual; the emulator has no cache, so this shows what stock asks for, not what caches would do.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess

from . import two_boot
from .film_capture import shoot
from .film_processing_mod import LLVM
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board
from .stock_image import ROOT, load

ENTRIES = (0x4262c, 0x42634, 0x4263c, 0x42644)
OPERATIONS = {0x4262c: 'instruction invalidate', 0x42634: 'clean invalidate', 0x4263c: 'clean', 0x42644: 'invalidate'}
MARKERS = {0x1cb52f4: 'start', 0x1cb57a4: 'begin', 0x1cb553c: 'submit', 0x1cb56c4: 'complete'}
CODE, COUNT, RING, ROWS = 0x520000, 0x56f000, 0x570000, 0x8000
WORK = ROOT / '.tools/x100t-dev/reports/cache/stub'


def thunk(index, entry, original):
    return f'''t{index}:
    push {{r3, r4, r5}}
    movw r3, #:lower16:{COUNT}
    movt r3, #:upper16:{COUNT}
    ldr r4, [r3]
    add r5, r4, #1
    str r5, [r3]
    movw r5, #{ROWS}
    cmp r4, r5
    bhs 1f
    movw r3, #:lower16:{RING}
    movt r3, #:upper16:{RING}
    add r3, r3, r4, lsl #4
    movw r5, #:lower16:{entry}
    movt r5, #:upper16:{entry}
    str r5, [r3]
    str lr, [r3, #4]
    str r0, [r3, #8]
    str r1, [r3, #12]
1:
    pop {{r3, r4, r5}}
    .word {original:#x}
    b back{index}
'''


def build(words):
    WORK.mkdir(parents=True, exist_ok=True)
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    entries = ENTRIES + tuple(MARKERS)
    text = '.syntax unified\n.arch armv7-r\n.arm\n.text\n' + ''.join(thunk(i, entry, word) for i, (entry, word) in enumerate(zip(entries, words)))
    (WORK / 'trace.S').write_text(text)
    run(LLVM / 'clang.exe', '--target=armv7r-none-eabi', '-marm', '-c', WORK / 'trace.S', '-o', WORK / 'trace.o')
    (WORK / 'trace.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text) }} }}\n')
    run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', WORK / 'trace.ld', *[f'--defsym=back{i}={entry + 4:#x}' for i, entry in enumerate(entries)],
        WORK / 'trace.o', '-o', WORK / 'trace.elf')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'trace.elf', WORK / 'trace.bin')
    names = subprocess.run([str(LLVM / 'llvm-nm.exe'), str(WORK / 'trace.elf')], check=True, capture_output=True, text=True).stdout
    return (WORK / 'trace.bin').read_bytes(), {line.split()[2]: int(line.split()[0], 16) for line in names.splitlines() if len(line.split()) == 3}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--start', type=int, default=100_000)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    image = load('x100t-111')
    words = [image.u32(entry) for entry in ENTRIES]
    marks = [image.u32(entry) for entry in MARKERS]
    live = []
    for _ in range(4000):
        board.run(args.start)
        live = [int.from_bytes(bytes(board.inspect_memory(entry, 4)), 'little') for entry in ENTRIES]
        if live == words:
            break
    report = dict(failure=None, installed_at=board.instructions, stages=[])
    code, symbols = build(words + marks)
    board.write_memory(CODE, code)
    board.write_memory(COUNT, bytes(4))
    for index, entry in enumerate(ENTRIES):
        board.write_memory(entry, struct.pack('<I', 0xea000000 | (((symbols[f't{index}'] - (entry + 8)) >> 2) & 0xffffff)))

    def count():
        return int.from_bytes(bytes(board.inspect_memory(COUNT, 4)), 'little')

    def stage(name):
        report['stages'].append([name, board.instructions, count()])
        print(report['stages'][-1], flush=True)

    try:
        board.run(150_000_000)
        stage('rec')
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        stage('menu')
        for index, entry in enumerate(MARKERS):
            if int.from_bytes(bytes(board.inspect_memory(entry, 4)), 'little') != marks[index]:
                raise ValueError('Seam code differs')
            target = symbols[f't{len(ENTRIES) + index}']
            board.write_memory(entry, struct.pack('<I', 0xea000000 | (((target - (entry + 8)) >> 2) & 0xffffff)))
        board.write_memory(COUNT, bytes(4))
        shoot(rec)
        stage('photo')
        rec.tap('K_PLAY', 4)
        rec.tap('K_PLAY', 3)
        stage('playback')
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    total = count()
    rows = struct.unpack(f'<{4 * min(total, ROWS)}I', bytes(board.inspect_memory(RING, 16 * min(total, ROWS))))
    names = {**OPERATIONS, **MARKERS}
    (args.output / 'sequence.json').write_text(json.dumps([[names.get(rows[i], hex(rows[i])), hex(rows[i + 1]), hex(rows[i + 2]), hex(rows[i + 3])] for i in range(0, len(rows), 4)]))
    table = {}
    for i in range(0, len(rows), 4):
        key = (OPERATIONS.get(rows[i], hex(rows[i])), hex(rows[i + 1]))
        row = table.setdefault(key, dict(calls=0, low=0xffffffff, high=0, largest=0, whole=0))
        row['calls'] += 1
        if rows[i + 2] == 0 or rows[i + 3] == 0:
            row['whole'] += 1
        else:
            row['low'] = min(row['low'], rows[i + 2])
            row['high'] = max(row['high'], rows[i + 2] + rows[i + 3])
            row['largest'] = max(row['largest'], rows[i + 3])
    report['total'] = total
    report['callers'] = [dict(operation=key[0], lr=key[1], low=hex(row['low']), high=hex(row['high']), **{k: row[k] for k in ('calls', 'largest', 'whole')}) for key, row in sorted(table.items())]
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], total)
    for row in report['callers']:
        print(row)


if __name__ == '__main__':
    main()
