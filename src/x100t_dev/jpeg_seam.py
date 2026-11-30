# SPDX-License-Identifier: GPL-2.0-or-later
"""Stop at each stock JPEG seam event during one shot and read its request and plane. Emulator only.

Branches at the seam entries are the investigation tracer's, in emulated RAM. No adapter and no
image change. Field offsets are X70's (decomp/app/media/metadata.h), so every value read here is
checked against the known X100T still plane before it is believed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct

from tools.emulator.prepare.exr2 import MmioWindow

from . import two_boot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .function_tracer import COUNT, ROWS, FunctionTracer
from .power_cycle import start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact, saved

SEAM = dict(start=0x1cb52f4, submit=0x1cb553c, retry=0x1cb55e4, complete=0x1cb56c4, begin=0x1cb57a4)
TABLE_SLOT = 0x1cbb5dc
PACKET = ('mode', 'shift', 'scale_x', 'scale_y', 'source_address', 'source_half_stride', 'source_width', 'source_height',
          'source_max_x', 'source_max_y', 'destination_address', 'destination_half_stride', 'margin_x', 'margin_y',
          'destination_width', 'destination_height', 'destination_max_x', 'destination_max_y')
SLICE = 2_000_000
FINE = 100_000
ENCODER = ((0xfff62100, 0xfff62104), (0xfff65010, 0xfff65014))


def u32(board, address):
    return int.from_bytes(bytes(board.inspect_memory(address, 4)), 'little')


def plane_hash(board, packet):
    """SHA-256 of the rectangle the packet describes, row by row."""
    address = packet['source_address'] & ~(1 << 30)
    pitch, width, height = packet['source_half_stride'] * 2, packet['source_width'] * 2, packet['source_height']
    digest = hashlib.sha256()
    for row in range(height):
        digest.update(bytes(board.inspect_memory(address + row * pitch, width)))
    return digest.hexdigest()


def read_request(board, request):
    """The Resize packet is inline at channel_a0.controls_3c, not behind a pointer."""
    packet = request + 0xa0 + 0x3c
    words = struct.unpack(f'<{len(PACKET)}I', bytes(board.inspect_memory(packet, 4 * len(PACKET))))
    return dict(request=hex(request), kind=u32(board, request + 0xc), synchronized=u32(board, request + 0xc0),
                width=u32(board, request + 0xa0), height=u32(board, request + 0xa4), buffer=hex(u32(board, request + 0xa8)),
                capacity=u32(board, request + 0xac), channel=[hex(u32(board, request + 0xa0 + 4 * i)) for i in range(15)], packet=dict(zip(PACKET, words)))


def plausible(packet):
    pitch = packet['source_half_stride'] * 2
    return 0 < packet['source_width'] <= 4896 and 0 < packet['source_height'] <= 3264 and pitch >= packet['source_width'] * 2 and packet['source_address'] % 16 == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path)
    parser.add_argument('--slices', type=int, default=2400)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes() if source else NAND.read_bytes(), (source / 'packet.txt').read_text() if source else two_boot.JAKE_RECORDED_PACKET,
                      args.output, (source / 'card.bin').read_bytes() if source else CARD.read_bytes())
    board = rec.board
    report = dict(failure=None, events=[])
    board.run(150_000_000)
    report['table_slot_at_rec'] = hex(u32(board, TABLE_SLOT))
    report['seam_words_at_rec'] = {name: hex(u32(board, at)) for name, at in SEAM.items()}
    names = {at: name for name, at in SEAM.items()}
    tracer = FunctionTracer(board, [(at, at + 4) for at in SEAM.values()])
    report['hooked'] = [names[entry] for entry, _ in tracer.items]
    report['tracer'] = tracer.install()
    seen = 0
    planes = []

    def drain():
        nonlocal seen
        count = min(u32(board, COUNT), ROWS)
        for entry, r0, r1, caller in tracer.rows(count)[seen:]:
            row = dict(name=names.get(entry, hex(entry)), r0=hex(r0), r1=hex(r1), caller=hex(caller), instructions=board.instructions, ticks=modes(board)['ticks'])
            request = 0
            if row['name'] == 'begin':
                request = u32(board, r0 + 0x28)
                row['self_pointer'] = u32(board, r0 + 0x1c) == r0
            elif row['name'] == 'start':
                request = r1
            elif row['name'] in ('submit', 'complete', 'retry'):
                request = r0
            if 0x100000 <= request < 0x20000000:
                row.update(read_request(board, request))
                if row['name'] == 'begin' and row['kind'] == 1 and plausible(row['packet']):
                    row['plane_at_begin'] = plane_hash(board, row['packet'])
                    planes.append(row['packet'])
            report['events'].append(row)
            print(json.dumps({key: value for key, value in row.items() if key != 'packet'}), flush=True)
        seen = count

    try:
        contact(rec, S1, PRESSED)
        hold(board, 2.5)
        tracer.arm()
        report['armed_at'] = board.instructions
        contact(rec, S2, PRESSED)
        report['s2_at'] = board.instructions
        board.begin_mmio_watch(tuple(MmioWindow(*window) for window in ENCODER), limit=20_000)
        for index in range(args.slices):
            board.run(FINE if index < 600 else SLICE)
            drain()
            if index == 640:
                contact(rec, S2, RELEASED)
                contact(rec, S1, RELEASED)
        report['encoder'] = [dict(a=hex(r.address), v=hex(r.value), pc=hex(r.pc), t=r.tick) for r in board.end_mmio_watch()]
        report['plane_after_shot'] = [plane_hash(board, packet) for packet in planes]
        report['photos'] = saved(board, args.output)
        report['final'] = modes(board)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:400]}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1, default=str))
    print(report['failure'], report.get('table_slot_at_rec'), report.get('hooked'), len(report['events']))


if __name__ == '__main__':
    main()
