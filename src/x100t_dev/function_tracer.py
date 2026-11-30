# SPDX-License-Identifier: GPL-2.0-or-later
"""Record every function entered in an address range, from a chosen moment. Investigation only.

Emulated RAM only. Patches function entries with branches to small thunks after checking
stock bytes. Candidates are APCS prologues: push with lr followed by add fp, sp.
"""
import os
import struct
import subprocess

from .entry_tracer import independent
from .film_processing_mod import LLVM
from .stock_image import ROOT, load

CODE = 0x520000
COUNT = 0x58fff0
RING = 0x590000
ROWS = 0x6000
WORK = ROOT / '.tools/x100t-dev/reports/bracket/function-tracer' / str(os.getpid())


def entries(ranges):
    image = load('x100t-111')
    found = []
    for low, high in ranges:
        for at in range(low, high, 4):
            if image.has(at, 8):
                first, second = image.u32(at), image.u32(at + 4)
                if first & 0xffff4000 == 0xe92d4000 and second & 0xfffff000 == 0xe28db000:
                    found.append((at, first))
    return found


def source(items):
    lines = ['.syntax unified', '.arm', '.text',
             'log:', 'push {r2, r3, r4}', f'movw r2, #:lower16:{COUNT}', f'movt r2, #:upper16:{COUNT}', 'ldr r3, [r2]',
             f'movw r4, #{ROWS}', 'cmp r3, r4', 'bhs 1f', 'add r4, r3, #1', 'str r4, [r2]',
             f'movw r2, #:lower16:{RING}', f'movt r2, #:upper16:{RING}', 'add r2, r2, r3, lsl #4',
             'str lr, [r2]', 'str r0, [r2, #4]', 'str r1, [r2, #8]', 'str r12, [r2, #12]',
             '1:', 'pop {r2, r3, r4}', 'bx lr']
    for index, (entry, word) in enumerate(items):
        lines += [f't{index}:', 'mov r12, lr', 'bl log', 'mov lr, r12', f'.word {word:#x}', f'b back{index}']
    return '\n'.join(lines) + '\n'


def build(items):
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'tracer.S').write_text(source(items))
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    run(LLVM / 'clang.exe', '--target=armv7a-none-eabi', '-marm', '-c', WORK / 'tracer.S', '-o', WORK / 'tracer.o')
    (WORK / 'tracer.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text) }} }}\n')
    (WORK / 'defs.txt').write_text('\n'.join(f'--defsym=back{i}={entry + 4:#x}' for i, (entry, _) in enumerate(items)))
    run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', WORK / 'tracer.ld', f'@{WORK / "defs.txt"}', '-o', WORK / 'tracer.elf', WORK / 'tracer.o')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'tracer.elf', WORK / 'tracer.bin')
    return (WORK / 'tracer.bin').read_bytes()


class FunctionTracer:
    THUNK_BYTES = 20

    def __init__(self, board, ranges):
        self.board = board
        self.items = [(entry, word) for entry, word in entries(ranges) if independent(word)]

    def install(self):
        data = build(self.items)
        board = self.board
        if any(bytes(board.inspect_memory(CODE, len(data)))):
            raise ValueError('Tracer area is not empty')
        board.write_memory(CODE, data)
        board.write_memory(COUNT, struct.pack('<I', ROWS))
        self.base = base = CODE + len(data) - self.THUNK_BYTES * len(self.items)
        for index, (entry, word) in enumerate(self.items):
            if int.from_bytes(bytes(board.inspect_memory(entry, 4)), 'little') != word:
                raise ValueError(f'{entry:#x} differs from stock')
            delta = base + index * self.THUNK_BYTES - (entry + 8)
            board.write_memory(entry, struct.pack('<I', 0xea000000 | ((delta >> 2) & 0xffffff)))
        return len(self.items), len(data)

    def arm(self):
        self.board.write_memory(COUNT, struct.pack('<I', 0))

    def stop(self):
        self.board.write_memory(COUNT, struct.pack('<I', ROWS))

    def rows(self, count):
        raw = bytes(self.board.inspect_memory(RING, count * 16))
        base = self.base
        out = []
        for lr, r0, r1, caller in struct.iter_unpack('<4I', raw):
            index = (lr - 8 - base) // self.THUNK_BYTES
            out.append((self.items[index][0] if 0 <= index < len(self.items) else lr, r0, r1, caller))
        return out
