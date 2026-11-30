# SPDX-License-Identifier: GPL-2.0-or-later
"""Sentinel session across shooting, playback, menus, bracketing and auto power-off, with DMA checks.

Extends sentinel_probe. Every MMIO write whose value lands in a candidate range is kept as a possible
DMA or descriptor target. No adapter. One session per run: not proof of safety. Emulator only.
"""
import argparse
import json
import os
from pathlib import Path

from tools.emulator.prepare.exr2 import MmioWindow

from . import two_boot
from .film_capture import shoot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .power_cycle import run_to_halt, save_media, start_board
from .sentinel_probe import RANGES, changed, fill

CANDIDATES = ((0x4d0000, 0x600000), (0x7c0000, 0x840000))
WATCH_LIMIT = 12_000_000


def in_candidate(value):
    physical = value & ~(1 << 30)
    return any(low <= physical < high for low, high in CANDIDATES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path)
    parser.add_argument('--no-halt', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    source = args.media
    rec = start_board((source / 'nand.bin').read_bytes() if source else NAND.read_bytes(), (source / 'packet.txt').read_text() if source else two_boot.JAKE_RECORDED_PACKET,
                      args.output, (source / 'card.bin').read_bytes() if source else CARD.read_bytes())
    board = rec.board
    report = dict(limits='Writes only, one session, no reads. Not proof of safety.', failure=None, filled_at_instruction=board.instructions, stages=[])
    fill(board)

    def stage(name):
        report['stages'].append(dict(stage=name, modes=modes(board), rows=changed(board)))
        print(name, [row['changed_words'] for row in report['stages'][-1]['rows']], flush=True)

    board.run(150_000_000)
    stage('boot')
    board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=WATCH_LIMIT)
    try:
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)
        stage('photo')
        rec.tap('K_PLAY', 4)
        for key in 'RIGHT LEFT DISP_B DISP_B'.split():
            rec.tap(key, 1.5)
        rec.tap('K_PLAY', 3)
        stage('playback')
        rec.open_menu()
        for key in ['DOWN'] * 7 + ['LEFT'] + ['DOWN'] * 7 + ['RIGHT', 'EXE_M']:
            rec.tap(key, 0.8)
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        stage('menus')
        for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
            rec.tap(key, 0.8)
        shoot(rec)
        hold(board, 20)
        stage('bracket')
        for key in 'DRIVE UP UP UP UP EXE_M'.split():
            rec.tap(key, 0.8)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    try:
        rows = board.end_mmio_watch()
        report['mmio_rows'] = len(rows)
        hits = {}
        for row in rows:
            if row.operation.value == 'write' and in_candidate(row.value):
                key = (hex(row.address), hex(row.value))
                hits[key] = hits.get(key, 0) + 1
        report['candidate_values_written_to_mmio'] = [[*key, count] for key, count in sorted(hits.items())]
        report['mmio_watch_full'] = len(rows) >= WATCH_LIMIT
    except Exception as error:
        report['watch_error'] = f'{type(error).__name__}: {str(error)[:300]}'
    if report['failure'] is None and not args.no_halt:
        report['halt'] = run_to_halt(rec)
        stage('auto power-off')
        save_media(rec, args.output, report)
    (args.output / 'sentinel.json').write_text(json.dumps(report, indent=1, default=str))
    print(report['failure'], report.get('halt', {}).get('kind'), report.get('mmio_rows'), report.get('candidate_values_written_to_mmio'), report.get('watch_error'))


if __name__ == '__main__':
    main()
