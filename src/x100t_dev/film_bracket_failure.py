# SPDX-License-Identifier: GPL-2.0-or-later
"""Film bracket failure cases on stock firmware with the adapter. Emulator only.

Cards are formatted virtual media with one filler file, so stock measures free space itself.
Nothing here writes camera state: each case only changes the medium or the keys pressed.
"""
import argparse
import json
import os
from pathlib import Path
import struct

from fujimod._native.emulator import CardMedium
from fujimod.emulator.media import format_card
from tools.emulator.prepare.card import CardFiles

from . import two_boot
from .film_bracket_run import DRIVE, FACE_RESULT_TICKS, MEDIA, frames, release
from .film_processing_mod import BUILD
from .first_start import hold, modes
from .power_cycle import FILM_TOTAL, boot_install, film_list, start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact

CARD_SECTORS = 1 << 23
CLUSTER_SECTORS = 64
CLUSTER_BYTES = CLUSTER_SECTORS * 512
CASES = ('card-full', 'card-low', 'protected', 'half-press', 'back-during-save')


def filled_card(free_bytes, max_dirty=81920):
    """A valid FAT32 volume whose only file owns all but free_bytes of the data clusters."""
    medium = format_card([('FILLER.BIN', bytes(CLUSTER_BYTES))], sectors=CARD_SECTORS, sectors_per_cluster=CLUSTER_SECTORS,
                         max_dirty_sectors=max_dirty)
    geometry = json.loads(medium.geometry())
    clusters, fat_sectors = geometry['clusters'], geometry['fat_sectors']
    root = bytearray(b''.join(bytes(medium.sector(geometry['data_start'] + index)) for index in range(CLUSTER_SECTORS)))
    entry = root.find(b'FILLER  BIN')
    first = struct.unpack_from('<H', root, entry + 20)[0] << 16 | struct.unpack_from('<H', root, entry + 26)[0]
    keep = clusters - free_bytes // CLUSTER_BYTES
    last = keep + 1
    fat = bytearray(b''.join(bytes(medium.sector(geometry['fat_start'] + index)) for index in range(fat_sectors)))
    for cluster in range(first, last):
        struct.pack_into('<I', fat, cluster * 4, cluster + 1)
    struct.pack_into('<I', fat, last * 4, 0x0fffffff)
    struct.pack_into('<I', root, entry + 28, (last - first + 1) * CLUSTER_BYTES)
    for copy in range(2):
        medium.write_sectors(geometry['fat_start'] + copy * fat_sectors, bytes(fat))
    medium.write_sectors(geometry['data_start'], bytes(root))
    info = bytearray(medium.sector(geometry['partition_start'] + 1))
    struct.pack_into('<II', info, 488, clusters + 1 - last, last + 1)
    medium.write_sectors(geometry['partition_start'] + 1, bytes(info))
    return medium.to_bytes(), (last - first + 1) * CLUSTER_BYTES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=CASES)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--free-mib', type=int, default=0)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    card = (MEDIA / 'card.bin').read_bytes()
    report = dict(case=args.case, failure=None)
    if args.case in ('card-full', 'card-low'):
        card, report['filler_bytes'] = filled_card(args.free_mib * 1024 * 1024)
        report['free_mib'] = args.free_mib
    rec = start_board((MEDIA / 'nand.bin').read_bytes(), (MEDIA / 'packet.txt').read_text(), args.output, card)
    board = rec.board
    if args.case == 'protected':
        CardFiles.for_board(board).retain(CardMedium.restored(card), True, True)
    manifest = json.loads((BUILD / 'manifest.json').read_text())
    try:
        adapter = boot_install(rec, manifest, BUILD, film_list(FILM_TOTAL), report)
        board.run(150_000_000)
        hold(board, 3)
        rec.capture('rec')
        for key in DRIVE.split():
            rec.tap(key, 0.8)
        rec.capture('drive')
        report['before'] = modes(board)
        if args.case == 'half-press':
            contact(rec, S1, PRESSED)
            hold(board, 2.5)
            contact(rec, S1, RELEASED)
        elif args.case == 'back-during-save':
            release(rec)
            hold(board, 1)
            rec.tap('DISP_B', 1)
            rec.capture('during')
        else:
            release(rec)
            hold(board, 2)
            rec.capture('refused')
        hold(board, 40)
        rec.capture('end')
        report['frames'] = frames(board, args.output, set())
        report['after'] = modes(board)
        report['adapter'] = adapter.read()
    except Exception as error:
        from .playback_probe import refusal
        report['failure'] = refusal(board, error)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ('frames', 'adapter', 'boot_placed')})[:700])
    print([(f['file'], f['film_mode'], f['sequence']) for f in report.get('frames', [])])


if __name__ == '__main__':
    main()
