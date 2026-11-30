# SPDX-License-Identifier: GPL-2.0-or-later
"""Log stock routine entries for investigation. Emulated RAM only, never part of an adapter.

Each traced entry branches to a thunk that records id, r0, r1 and lr in a ring, runs the
displaced first instruction, and returns to entry+4. The displaced word must be position
independent, which is checked. Code goes in a scratch area of the emulated region.
"""
import json
from pathlib import Path
import struct
import subprocess

from .film_processing_mod import LLVM, branch
from .stock_image import ROOT, load

CODE = 0x580000
COUNT = 0x58fff0
RING = 0x590000
ROWS = 0x4000
WORK = ROOT / '.tools/x100t-dev/reports/bracket/tracer'


def source(entries):
    lines = ['.syntax unified', '.arm', '.text']
    for index, (name, entry, word) in enumerate(entries):
        lines += [f't{index}:', 'push {r2, r3}', f'movw r2, #:lower16:{COUNT}', f'movt r2, #:upper16:{COUNT}', 'ldr r3, [r2]',
                  'add r3, r3, #1', 'str r3, [r2]', 'sub r3, r3, #1', f'movw r2, #{ROWS - 1}', 'and r3, r3, r2',
                  f'movw r2, #:lower16:{RING}', f'movt r2, #:upper16:{RING}', 'add r2, r2, r3, lsl #4',
                  f'movw r3, #{index}', 'str r3, [r2]', 'str r0, [r2, #4]', 'str r1, [r2, #8]', 'str lr, [r2, #12]',
                  'pop {r2, r3}', f'.word {word:#x}', f'b back{index}', f'.global t{index}']
    for index, (name, entry, word) in enumerate(entries):
        lines += [f'.global back{index}']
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
    names = {}
    for line in [l for l in run(LLVM / "llvm-nm.exe", WORK / "tracer.elf").stdout.splitlines() if len(l.split()) == 3]:
        value, _, name = line.split()
        names[name] = int(value, 16)
    return (WORK / 'tracer.bin').read_bytes(), names


def independent(word):
    """Accept push and simple register moves; refuse anything PC relative or a branch."""
    return word & 0xffff0000 == 0xe92d0000 or word & 0xfff00000 == 0xe52d0000 or word & 0xfff0f000 == 0xe1a00000


class EntryTracer:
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
        data, names = build(self.entries)
        board = self.board
        if any(bytes(board.inspect_memory(CODE, len(data)))):
            raise ValueError('Tracer area is not empty')
        board.write_memory(CODE, data)
        for index, (name, entry, word) in enumerate(self.entries):
            if int.from_bytes(bytes(board.inspect_memory(entry, 4)), 'little') != word:
                raise ValueError(f'{name}: entry differs from stock')
            target = names[f't{index}']
            delta = target - (entry + 8)
            board.write_memory(entry, struct.pack('<I', 0xea000000 | ((delta >> 2) & 0xffffff)))

    def rows(self):
        board = self.board
        count = int.from_bytes(bytes(board.inspect_memory(COUNT, 4)), 'little')
        raw = bytes(board.inspect_memory(RING, min(count, ROWS) * 16))
        return count, [dict(name=self.entries[i][0], r0=hex(a), r1=hex(b), lr=hex(c))
                       for i, a, b, c in struct.iter_unpack('<4I', raw)]
