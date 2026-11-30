# SPDX-License-Identifier: GPL-2.0-or-later
"""Count stock's prefetch and data aborts through boot, shots and playback, and log each one's address.

Stubs in emulated RAM record the faulting return address and fault address, then run stock's handler.
The fault model is the emulator's R-profile MPU, which is an architectural model, not a measurement
of the camera. Emulator only.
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

PREFETCH, DATA = 0x8a073c, 0x8a07f0
CODE, COUNT, RING, ROWS = 0x520000, 0x56f000, 0x56f100, 0x100
WORK = ROOT / '.tools/x100t-dev/reports/boot/guard-stub'


def thunk(name, kind, fault_register, original, back):
    return f'''{name}:
    push {{r0, r1, r2}}
    movw r0, #:lower16:{COUNT}
    movt r0, #:upper16:{COUNT}
    ldr r1, [r0]
    add r2, r1, #1
    str r2, [r0]
    cmp r1, #{ROWS}
    bhs 1f
    movw r0, #:lower16:{RING}
    movt r0, #:upper16:{RING}
    add r0, r0, r1, lsl #4
    mov r1, #{kind}
    str r1, [r0]
    str lr, [r0, #4]
    mrc p15, 0, r1, c6, c0, {fault_register}
    str r1, [r0, #8]
    mrs r1, spsr
    str r1, [r0, #12]
1:
    pop {{r0, r1, r2}}
    .word {original:#x}
    b {back}
'''


def build(prefetch_word, data_word):
    WORK.mkdir(parents=True, exist_ok=True)
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    text = '.syntax unified\n.arch armv7-r\n.arm\n.text\n' + thunk('prefetch', 1, 2, prefetch_word, 'prefetch_back') + thunk('data', 2, 0, data_word, 'data_back')
    (WORK / 'guard.S').write_text(text)
    run(LLVM / 'clang.exe', '--target=armv7r-none-eabi', '-marm', '-c', WORK / 'guard.S', '-o', WORK / 'guard.o')
    (WORK / 'guard.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text) }} }}\n')
    run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', WORK / 'guard.ld', f'--defsym=prefetch_back={PREFETCH + 4:#x}', f'--defsym=data_back={DATA + 4:#x}',
        WORK / 'guard.o', '-o', WORK / 'guard.elf')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'guard.elf', WORK / 'guard.bin')
    run(LLVM / 'llvm-nm.exe', WORK / 'guard.elf')
    symbols = subprocess.run([str(LLVM / 'llvm-nm.exe'), str(WORK / 'guard.elf')], check=True, capture_output=True, text=True).stdout
    table = {line.split()[2]: int(line.split()[0], 16) for line in symbols.splitlines() if len(line.split()) == 3}
    return (WORK / 'guard.bin').read_bytes(), table


def branch(site, target):
    return struct.pack('<I', 0xea000000 | (((target - (site + 8)) >> 2) & 0xffffff))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path)
    parser.add_argument('--start', type=int, default=100_000, help='instructions between checks for the handlers')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes() if source else NAND.read_bytes(), (source / 'packet.txt').read_text() if source else two_boot.JAKE_RECORDED_PACKET,
                      args.output, (source / 'card.bin').read_bytes() if source else CARD.read_bytes())
    board = rec.board
    report = dict(failure=None, stages=[])
    image = load('x100t-111')
    words = image.u32(PREFETCH), image.u32(DATA)
    report['handler_words'] = [hex(word) for word in words]
    live = []
    for _ in range(4000):
        board.run(args.start)
        live = [int.from_bytes(bytes(board.inspect_memory(at, 4)), 'little') for at in (PREFETCH, DATA)]
        if live == list(words):
            break
    report['live_words'] = [hex(word) for word in live]
    report['installed_at'] = board.instructions

    def count():
        return int.from_bytes(bytes(board.inspect_memory(COUNT, 4)), 'little')

    def stage(name):
        report['stages'].append([name, board.instructions, count()])
        print(report['stages'][-1], flush=True)

    try:
        if live != list(words):
            raise ValueError('Handler not loaded yet')
        code, table = build(*words)
        board.write_memory(CODE, code)
        board.write_memory(COUNT, bytes(4))
        board.write_memory(PREFETCH, branch(PREFETCH, table['prefetch']))
        board.write_memory(DATA, branch(DATA, table['data']))
        board.run(150_000_000)
        stage('rec')
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        stage('menu')
        shoot(rec)
        stage('photo')
        rec.tap('K_PLAY', 4)
        rec.tap('K_PLAY', 3)
        stage('playback')
        for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
            rec.tap(key, 0.8)
        shoot(rec)
        hold(board, 20)
        stage('bracket')
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    total = count()
    rows = struct.unpack(f'<{4 * min(total, ROWS)}I', bytes(board.inspect_memory(RING, 16 * min(total, ROWS))))
    report['total'] = total
    report['rows'] = [dict(kind='prefetch' if rows[i] == 1 else 'data', lr=hex(rows[i + 1]), address=hex(rows[i + 2]), spsr=hex(rows[i + 3])) for i in range(0, len(rows), 4)]
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], total, report['rows'][:12])


if __name__ == '__main__':
    main()
