# SPDX-License-Identifier: GPL-2.0-or-later
"""Run stock X100T's CPU linear-to-tile routine on known patterns, on a booted emulated camera.

The routine is the fallback beside the hardware copy whose control is 2 (X70 0xb92ea0, X100T 0xb96290).
A stub in emulated RAM calls it from the graphics task at the copy dispatcher's entry, then runs the
original instruction and returns. This shows the CPU path only. The hardware's control 2 is inferred
to match because stock uses the two interchangeably for one destination.
"""
import argparse
import json
from pathlib import Path
import struct
import subprocess

from . import two_boot
from .film_processing_mod import LLVM
from .film_processing_run import CARD, NAND
from .first_start import hold
from .power_cycle import start_board
from .stock_image import ROOT

TILE_CPU = 0xb96290
SITE = 0xbd12bc
CODE, FLAG, PARAMS = 0x520000, 0x56f000, 0x56f010
SOURCE, DESTINATION = 0x540000, 0x550000
WORK = ROOT / '.tools/x100t-dev/reports/boot/gfx/tile-stub'
SHAPES = ((8, 8, 0, 0), (16, 8, 0, 0), (32, 16, 0, 0), (128, 32, 0, 0), (128, 32, 1, 0), (128, 32, 0, 1))


def stub(original):
    lines = ['.syntax unified', '.arm', '.text', 'entry:', 'push {r0-r12, lr}',
             f'movw r4, #:lower16:{FLAG}', f'movt r4, #:upper16:{FLAG}', 'ldr r5, [r4]', 'cmp r5, #0', 'bne 2f',
             'mov r5, #1', 'str r5, [r4]', f'movw r6, #:lower16:{PARAMS}', f'movt r6, #:upper16:{PARAMS}',
             'sub sp, sp, #32', 'mov r7, #0', '1:', 'add r8, r6, #16', 'ldr r9, [r8, r7]', 'str r9, [sp, r7]',
             'add r7, r7, #4', 'cmp r7, #32', 'bne 1b', 'ldm r6, {r0, r1, r2, r3}',
             f'movw r12, #:lower16:{TILE_CPU}', f'movt r12, #:upper16:{TILE_CPU}', 'blx r12', 'add sp, sp, #32',
             'mov r5, #2', 'str r5, [r4]', '2:', 'pop {r0-r12, lr}', f'.word {original:#x}', 'b back']
    return '\n'.join(lines) + '\n'


def build(original):
    WORK.mkdir(parents=True, exist_ok=True)
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    (WORK / 'stub.S').write_text(stub(original))
    run(LLVM / 'clang.exe', '--target=armv7a-none-eabi', '-marm', '-c', WORK / 'stub.S', '-o', WORK / 'stub.o')
    (WORK / 'stub.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text) }} }}\n')
    run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', WORK / 'stub.ld', f'--defsym=back={SITE + 4:#x}', WORK / 'stub.o', '-o', WORK / 'stub.elf')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'stub.elf', WORK / 'stub.bin')
    return (WORK / 'stub.bin').read_bytes()


def morton_offset(width, x, y):
    """Word offset in Morton 8x8 tiles, as the emulator's copy_untile reads them."""
    tile = (y >> 3) * (width >> 3) + (x >> 3)
    local_y = (y & 1) << 1 | (y & 2) << 2 | (y & 4) << 3
    local_x = (x & 1) | (x & 2) << 1 | (x & 4) << 2
    return tile * 64 + local_y + local_x


def u32(board, address):
    return int.from_bytes(bytes(board.inspect_memory(address, 4)), 'little')


def one(rec, width, height, flip, convert):
    board = rec.board
    words = [0x11000000 + index for index in range(width * height)]
    board.write_memory(SOURCE, struct.pack(f'<{len(words)}I', *words))
    board.write_memory(DESTINATION, bytes(width * height * 4))
    board.write_memory(PARAMS, struct.pack('<12I', width, height, 0, 4, width, height, width, height, SOURCE, DESTINATION, flip, convert))
    board.write_memory(FLAG, struct.pack('<I', 0))
    for key in ('DISP_B', 'DISP_B') * 12:
        rec.tap(key, 0.5)
        if u32(board, FLAG) == 2:
            break
    state = u32(board, FLAG)
    output = struct.unpack(f'<{len(words)}I', bytes(board.inspect_memory(DESTINATION, width * height * 4)))
    top_down, bottom_up = [0] * len(words), [0] * len(words)
    for y in range(height):
        for x in range(width):
            top_down[morton_offset(width, x, y)] = words[y * width + x]
            bottom_up[morton_offset(width, x, height - 1 - y)] = words[y * width + x]
    return dict(width=width, height=height, flip=flip, convert=convert, ran=state == 2, top_down_equal=list(output) == top_down,
                bottom_up_equal=list(output) == bottom_up, same_words=sorted(output) == sorted(words), first_words=[hex(value) for value in output[:10]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    board.run(150_000_000)
    original = u32(board, SITE)
    data = build(original)
    board.write_memory(CODE, data)
    board.write_memory(FLAG, struct.pack('<I', 1))
    delta = CODE - (SITE + 8)
    board.write_memory(SITE, struct.pack('<I', 0xea000000 | ((delta >> 2) & 0xffffff)))
    rows = []
    for shape in SHAPES:
        rows.append(one(rec, *shape))
        print(rows[-1], flush=True)
    (args.output / 'proof.json').write_text(json.dumps(dict(routine=hex(TILE_CPU), site=hex(SITE), site_word=hex(original), rows=rows), indent=1))


if __name__ == '__main__':
    main()
