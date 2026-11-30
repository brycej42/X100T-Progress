# SPDX-License-Identifier: GPL-2.0-or-later
"""Which 4 KiB pages of low DRAM does stock change across a session? No adapter. Emulator only.

Unchanged in these runs is not proof of safety: other modes, firmware paths and hardware may use a
page. This narrows candidates and rules pages out. It can never establish a safe region.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

from . import two_boot
from .film_capture import shoot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import start_board
from .stock_image import load

LOW, HIGH, PAGE = 0, 0x2000000, 0x1000
BREAK = 0xb681c8


def heap_break(board):
    return int.from_bytes(bytes(board.inspect_memory(BREAK, 4)), 'little')


def digests(board):
    raw = bytes(board.inspect_memory(LOW, HIGH - LOW))
    return {at: (hashlib.blake2b(raw[at:at + PAGE], digest_size=8).digest(), not any(raw[at:at + PAGE])) for at in range(0, HIGH - LOW, PAGE)}


def ranges(pages):
    out = []
    for page in sorted(pages):
        if out and out[-1][1] == page:
            out[-1][1] = page + PAGE
        else:
            out.append([page, page + PAGE])
    return [[hex(a), hex(b), (b - a) // 1024] for a, b in out]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    if args.media:
        rec = start_board((args.media / 'nand.bin').read_bytes(), (args.media / 'packet.txt').read_text(), args.output, (args.media / 'card.bin').read_bytes())
    else:
        rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    stages = []
    board.run(150_000_000)
    stages.append(('rec', digests(board)))
    breaks = [hex(heap_break(board))]
    rec.open_menu()
    stages.append(('menu', digests(board)))
    rec.tap('DISP_B', 1)
    rec.tap('DISP_B', 1)
    hold(board, 2)
    shoot(rec)
    stages.append(('photo', digests(board)))
    rec.tap('K_PLAY', 4)
    stages.append(('playback', digests(board)))
    rec.tap('K_PLAY', 3)
    stages.append(('rec-again', digests(board)))
    for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
        rec.tap(key, 0.8)
    shoot(rec)
    hold(board, 20)
    stages.append(('bracket', digests(board)))
    breaks.append(hex(heap_break(board)))
    image = load('x100t-111')
    loaded = [(region.address, region.address + len(region.data)) for region in image.regions]
    first = stages[0][1]
    changed, nonzero = set(), set()
    for _, pages in stages:
        for at, (digest, zero) in pages.items():
            if digest != first[at][0]:
                changed.add(at)
            if not zero:
                nonzero.add(at)
    outside = [at for at in range(LOW, HIGH, PAGE) if not any(a < at + PAGE and at < b for a, b in loaded)]
    quiet = [at for at in outside if at not in changed and at not in nonzero]
    report = dict(heap_breaks=breaks, limits='One session: boot, menu, one photo, playback, one bracket. Not proof of safety.', stages=[name for name, _ in stages], modes=modes(board),
                  loaded=[[hex(a), hex(b)] for a, b in loaded], changed_pages=len(changed), nonzero_pages=len(nonzero),
                  outside_loaded_pages=len(outside), outside_loaded_written=ranges([at for at in outside if at in nonzero]),
                  zero_and_unchanged_outside_loaded=ranges(quiet))
    (args.output / 'census.json').write_text(json.dumps(report, indent=1))
    print({k: v for k, v in report.items() if k not in ('outside_loaded_written', 'zero_and_unchanged_outside_loaded')})
    print('quiet', report['zero_and_unchanged_outside_loaded'][:24])
    print('written', report['outside_loaded_written'][:24])


if __name__ == '__main__':
    main()
