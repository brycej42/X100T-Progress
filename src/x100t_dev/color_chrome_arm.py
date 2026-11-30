# SPDX-License-Identifier: GPL-2.0-or-later
"""Taylor's Color Chrome rows, compiled to ARM and run by the emulated CPU at the stock begin slot.

Same scene as reports/color-chrome, whose plane was changed by the host. Here no host code touches
pixels: stock calls the pass, and stock encodes the result. Emulated RAM only. This uses the
X100VI-fitted law unchanged, so it shows execution on X100T, not X100T color accuracy.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess

from . import two_boot
from .film_bracket_run import FACE_RESULT_TICKS
from .film_capture import patch_means
from .film_processing_mod import LLVM
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved
from .stock_image import ROOT

SLOT, BEGIN = 0x1cbb5dc, 0x1cb57a4
CODE, STATE = 0x520000, 0x56f000
DEV = ROOT / '.tools/x100t-dev'
TAYLOR = DEV / 'adapted/taylor/color-chrome'
WORK = DEV / 'reports/color-chrome/arm-build'


def build():
    WORK.mkdir(parents=True, exist_ok=True)
    run = lambda *argv: subprocess.run([str(a) for a in argv], check=True, capture_output=True, text=True)
    flags = ['--target=armv7r-none-eabi', '-mcpu=cortex-r4', '-marm', '-mfloat-abi=soft', '-O2', '-fno-strict-aliasing',
             '-ffreestanding', '-fno-builtin', '-I', TAYLOR / 'include']
    objects = []
    for source in (TAYLOR / 'color_chrome.c', TAYLOR / 'setting.c', TAYLOR / 'row.S', DEV / 'mod/x100t_chrome_pass.c', DEV / 'mod/x100t_chrome_entry.S'):
        target = WORK / (source.name + '.o')
        run(LLVM / 'clang.exe', *flags, '-c', source, '-o', target)
        objects.append(target)
    (WORK / 'pass.ld').write_text(f'SECTIONS {{ . = {CODE:#x}; .text : {{ *(.text.entry) *(.text*) *(.rodata*) }} .data : {{ *(.data*) }} .bss : {{ *(.bss*) *(COMMON) }} }}\n'
                                  f'x100t_pass_state = {STATE:#x};\n')
    run(DEV / 'arm-bin/arm-ld.exe', '-T', WORK / 'pass.ld', *objects, '-o', WORK / 'pass.elf')
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', '--set-section-flags', '.bss=alloc,load,contents', WORK / 'pass.elf', WORK / 'pass.bin')
    return (WORK / 'pass.bin').read_bytes()


def u32(board, address):
    return int.from_bytes(bytes(board.inspect_memory(address, 4)), 'little')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--effect', type=int, default=0)
    parser.add_argument('--blue', type=int, default=2)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = None
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes(), scale=1.0)
    board = rec.board
    board.run(150_000_000)
    if u32(board, SLOT) != BEGIN:
        raise ValueError('Begin slot differs from stock')
    code = build()
    if CODE + len(code) > STATE:
        raise ValueError('Pass exceeds its scratch area')
    board.write_memory(CODE, code)
    board.write_memory(STATE, struct.pack('<8I', 0, 0, 0, 0, 0, args.effect, args.blue, 0))
    board.write_memory(SLOT, struct.pack('<I', CODE))
    report = dict(failure=None, effect=args.effect, blue=args.blue, code_bytes=len(code))
    try:
        contact(rec, S1, PRESSED)
        hold(board, 2.5)
        contact(rec, S2, PRESSED)
        hold(board, 0.3)
        contact(rec, S2, RELEASED)
        contact(rec, S1, RELEASED)
        hold(board, 14)
        state = struct.unpack('<8I', bytes(board.inspect_memory(STATE, 32)))
        report.update(ran=state[0], setting=state[1], prepare=state[2], pairs_written=state[3], plane=hex(state[4]))
        photos = saved(board, args.output)
        path = args.output / Path(photos[-1]['path']).name
        report.update(photos=photos, bytes=photos[-1]['bytes'], sha256=photos[-1]['sha256'], patches=patch_means(path), final=modes(board))
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:400]}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print({key: report.get(key) for key in ('failure', 'ran', 'setting', 'prepare', 'pairs_written', 'plane', 'bytes', 'sha256', 'code_bytes')})
    print(report.get('patches', [])[:3])


if __name__ == '__main__':
    main()
