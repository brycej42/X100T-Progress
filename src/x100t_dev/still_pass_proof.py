# SPDX-License-Identifier: GPL-2.0-or-later
"""Prove the still seam from emulated ARM: a pass at the begin slot marks the plane before encode.

Follows Taylor's lib/still-passes shape: the metadata begin slot runs a pass over the primary's plane,
then calls stock's begin. The pass here is a fixed white rectangle, so the JPEG shows whether ARM code
at this seam reaches the encoder. It is not grain or Color Chrome. Emulated RAM only.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

import numpy as np
from PIL import Image

from . import two_boot
from .film_capture import shoot
from .film_processing_mod import LLVM
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board
from .shutter_probe import saved
from .stock_image import ROOT

SLOT, BEGIN = 0x1cbb5dc, 0x1cb57a4
CODE, RUNS = 0x520000, 0x56f000
ROW, COLUMN, ROWS, WORDS = 1000, 2000, 256, 128  # WORDS of two pixels each.
WHITE = 0x8080ffff  # Y0 Y1 Cb Cr
WORK = ROOT / '.tools/x100t-dev/reports/jpeg/pass-stub'


def stub():
    return f'''.syntax unified
.arm
.text
entry:
    push {{r0-r8, lr}}
    ldr r4, [r0, #0x28]
    ldr r5, [r4, #0xc]
    cmp r5, #1
    bne done
    ldr r5, [r4, #0xc0]
    cmp r5, #1
    bne done
    movw r6, #:lower16:{RUNS}
    movt r6, #:upper16:{RUNS}
    ldr r5, [r6]
    cmp r5, #0
    bne done
    mov r5, #1
    str r5, [r6]
    ldr r5, [r4, #0xec]     @ packet source_address
    ldr r7, [r4, #0xf0]     @ packet source_half_stride
    lsl r7, r7, #1
    movw r8, #{ROW}
    mla r5, r7, r8, r5
    add r5, r5, #{COLUMN * 2}
    movw r8, #{ROWS}
    movw r1, #:lower16:{WHITE}
    movt r1, #:upper16:{WHITE}
1:
    mov r2, r5
    mov r3, #{WORDS}
2:
    str r1, [r2], #4
    subs r3, r3, #1
    bne 2b
    add r5, r5, r7
    subs r8, r8, #1
    bne 1b
done:
    pop {{r0-r8, lr}}
    movw r12, #:lower16:{BEGIN}
    movt r12, #:upper16:{BEGIN}
    bx r12
'''


def build():
    WORK.mkdir(parents=True, exist_ok=True)
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    (WORK / 'pass.S').write_text(stub())
    run(LLVM / 'clang.exe', '--target=armv7a-none-eabi', '-marm', '-c', WORK / 'pass.S', '-o', WORK / 'pass.o')
    (WORK / 'pass.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text) }} }}\n')
    run(ROOT / '.tools/x100t-dev/arm-bin/arm-ld.exe', '-T', WORK / 'pass.ld', WORK / 'pass.o', '-o', WORK / 'pass.elf')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', WORK / 'pass.elf', WORK / 'pass.bin')
    return (WORK / 'pass.bin').read_bytes()


def u32(board, address):
    return int.from_bytes(bytes(board.inspect_memory(address, 4)), 'little')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--control', action='store_true', help='same shot with the slot unchanged')
    parser.add_argument('--playback', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    report = dict(failure=None, control=args.control)
    board.run(150_000_000)
    report['slot_before'] = hex(u32(board, SLOT))
    if report['slot_before'] != hex(BEGIN):
        raise ValueError('Begin slot differs from stock')
    if not args.control:
        board.write_memory(CODE, build())
        board.write_memory(RUNS, bytes(4))
        board.write_memory(SLOT, struct.pack('<I', CODE))
    try:
        shoot(rec)
        report['runs'] = u32(board, RUNS)
        if args.playback:
            rec.tap('K_PLAY', 5)
            rec.capture('playback')
            rec.tap('K_PLAY', 3)
        report['slot_after'] = hex(u32(board, SLOT))
        photos = saved(board, args.output)
        report['photos'] = photos
        path = args.output / Path(photos[-1]['path']).name
        image = np.asarray(Image.open(path).convert('RGB'), dtype=np.int16)
        inside = image[ROW + 16:ROW + ROWS - 16, COLUMN + 16:COLUMN + 2 * WORDS - 16]
        outside = image[ROW + 16:ROW + ROWS - 16, COLUMN - 240:COLUMN - 16]
        report['inside_mean'] = [round(float(v), 2) for v in inside.mean((0, 1))]
        report['outside_mean'] = [round(float(v), 2) for v in outside.mean((0, 1))]
        report['shape'] = list(image.shape)
        report['final'] = modes(board)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:400]}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print({key: report.get(key) for key in ('failure', 'runs', 'inside_mean', 'outside_mean', 'shape')})


if __name__ == '__main__':
    main()
