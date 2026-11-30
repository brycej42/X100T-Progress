# SPDX-License-Identifier: GPL-2.0-or-later
"""Read stock's image-resource tables on the emulated X100T, at REC and during the effects pass.

Read only. Mirrors the checks in Jake's lib/record-memory: free bitmap slot, shared bucket count,
then overlap with live records. Field meanings are X70's; the addresses here come from X100T code.
"""
import argparse
import json
import os
from pathlib import Path
import struct

from . import two_boot
from .film_bracket_run import FACE_RESULT_TICKS
from .film_processing_run import CARD, NAND
from .first_start import modes
from .power_cycle import start_board
from .shutter_probe import PRESSED, RELEASED, S1, S2, contact
from .still_effects import FIELDS, STATE, Meter, install, u32

MAIN, EXTENDED, SELECTED = 0x13aed24, 0x13b0d3c, 0x180f700
BITMAPS, COUNTS, RECORDS = SELECTED + 4, SELECTED + 0x98e, SELECTED + 0x22fc


def group_address(board, index):
    if index <= 0x14:
        return MAIN + index * 16
    selected = u32(board, SELECTED)
    return EXTENDED + (selected * 73 - 0x15 + index) * 16


def live_records(board):
    rows = []
    raw = bytes(board.inspect_memory(RECORDS, 512 * 44))
    for index in range(512):
        frame, group, mode, code = struct.unpack_from('<hxxIIh', raw, index * 44)
        if not frame:
            break
        payload = struct.unpack_from('<7I', raw, index * 44 + 16)
        rows.append(dict(frame=frame, group=group, mode=mode, code=code, payload=payload))
    return rows


def extent(entry):
    if entry[0] != 0 or entry[1] >= 0x60000000:
        return None
    start = entry[1] & 0x3fffffff
    size = entry[2]
    if entry[3] and entry[5]:
        size = max(size, entry[3] * entry[5])
    if not size or size & 3 or start & 3 or start < 0x02000000 or start >= 0x20000000:
        return None
    return start, size


def survey(board):
    selected = u32(board, SELECTED)
    records = live_records(board)
    spans = [extent(row['payload']) for row in records if row['payload'][0] == 0]
    spans = [span for span in spans if span]
    groups = []
    for index in range(0x5e):
        at = group_address(board, index)
        handle, count, _, bucket, entries = struct.unpack('<IhHiI', bytes(board.inspect_memory(at, 16)))
        if not handle or count <= 0 or count > 200 or not entries or bucket < 0 or bucket > 14:
            continue
        bitmap = bytes(board.inspect_memory(BITMAPS + index * 26, 26))
        free, largest, busy = [], 0, 0
        for slot in range(count):
            if bitmap[slot >> 3] & (0x80 >> (slot & 7)):
                busy += 1
                continue
            if bucket and int.from_bytes(bytes(board.inspect_memory(COUNTS + 2 * ((bucket - 1) * 201 + slot + 1), 2)), 'little'):
                busy += 1
                continue
            entry = struct.unpack('<7I', bytes(board.inspect_memory(entries + slot * 28, 28)))
            span = extent(entry)
            if not span:
                continue
            if any(span[0] < other[0] + other[1] and other[0] < span[0] + span[1] for other in spans):
                continue
            free.append([slot, hex(span[0]), span[1]])
            largest = max(largest, span[1])
        groups.append(dict(index=hex(index), handle=hex(handle), count=count, bucket=bucket, busy=busy, free=len(free), largest=largest, first=free[:3]))
    return dict(selected=selected, records=len(records), live_spans=[[hex(a), b] for a, b in spans], groups=groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = None
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', FACE_RESULT_TICKS)
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes(), scale=1.0)
    board = rec.board
    board.run(150_000_000)
    report = dict(rec=survey(board), rec_modes=modes(board))
    install(board, dict(strength=1, size=1, seed=1, cache=2))
    meter = Meter(board)
    contact(rec, S1, PRESSED)
    meter.run(2.5)
    report['half_press'] = survey(board)
    contact(rec, S2, PRESSED)
    entered = STATE + 4 * FIELDS.index('entered')
    exited = STATE + 4 * FIELDS.index('exited')
    for _ in range(6000):
        board.run(1_000_000)
        if u32(board, entered) and not u32(board, exited):
            report['during_pass'] = survey(board)
            report['during_pass_at'] = board.instructions
            break
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    meter.run(14)
    report['after'] = survey(board)
    (args.output / 'survey.json').write_text(json.dumps(report, indent=1))
    for key in ('rec', 'half_press', 'during_pass', 'after'):
        row = report.get(key)
        if row:
            usable = [g for g in row['groups'] if g['largest'] >= 540 * 1024]
            print(key, 'selected', row['selected'], 'records', row['records'], 'spans', len(row['live_spans']), 'groups', len(row['groups']), 'usable', [(g['index'], g['free'], g['largest'], g['bucket']) for g in usable][:12])


if __name__ == '__main__':
    main()
