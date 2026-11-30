# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 Gate 5: the run-time descriptor directory behind flash sites F16 (0x94e23c) and F19 (0x94e350). 0x920974(id) walks
0x24-byte entries through the pointer word at 0x8A0000 until an id of -1; the loaders take destination [e+4], flash
offset [e+0x14] and byte length [e+0x18]. This session (stock only) watches the pointer word and the first 64 KiB it
points to (second pass with --table), records who writes them (CPU store with PC, or a device write), and reads the
entries after boot with inspect_memory. Inspection only: nothing is written. Emulator only. No camera."""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
from x100t_dev import two_boot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.power_cycle import start_board

POINTER = 0x8A0000
CANDIDATE = (0x4D0000, 0x600000)


def u32(board, a):
    return int.from_bytes(bytes(board.inspect_memory(a, 4)), 'little')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--table', type=lambda v: int(v, 0), help='also watch [table, table+0x10000)')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board, native = rec.board, rec.board._native
    ranges = [(POINTER, POINTER + 4)] + ([(args.table, args.table + 0x10000)] if args.table else [])
    native.memory_watch_begin(ranges, limit=500_000)
    report = dict(watch=[[hex(a), hex(b)] for a, b in ranges], failure=None)
    try:
        board.run(150_000_000)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    state = native.memory_watch_state()
    writers = {}
    for r in state['records']:
        if r['source'].endswith('read'):
            continue
        key = '%s pc=%s %s' % (r['source'], hex(r['pc']) if r['pc'] is not None else None,
                               'pointer' if POINTER <= r['physical'] < POINTER + 4 else 'table')
        w = writers.setdefault(key, dict(bytes=0, first=hex(r['physical']), last=hex(r['physical'])))
        w['bytes'] += r['size']
        w['last'] = hex(r['physical'])
    table = u32(board, POINTER)
    entries = []
    for k in range(64):
        e = table + 0x24 * k
        words = [u32(board, e + 4 * j) for j in range(9)]
        if words[0] == 0xFFFFFFFF:
            break
        dest, flash, length = words[1], words[5], words[6]
        blocks = (length + 0x1FFFF) >> 17
        p = dest & 0x3FFFFFFF
        end = p + blocks * 0x20000
        entries.append(dict(index=k, address=hex(e), id=words[0], dest=hex(dest), flash=hex(flash), length=hex(length),
                            blocks=blocks, span=[hex(p), hex(end)], words=[hex(w) for w in words],
                            overlaps_candidate=p < CANDIDATE[1] and end > CANDIDATE[0],
                            gap_below_candidate=hex(CANDIDATE[0] - end) if end <= CANDIDATE[0] else None,
                            gap_above_candidate=hex(p - CANDIDATE[1]) if p >= CANDIDATE[1] else None))
    report.update(pointer=hex(table), entries=entries, violation=state['violation'], writers=writers,
                  terminated=len(entries) < 64)
    (args.output / 'directory.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], report['pointer'], len(entries), [ (e['id'], e['span']) for e in entries ], writers)


if __name__ == '__main__':
    main()
