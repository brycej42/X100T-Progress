# SPDX-License-Identifier: GPL-2.0-or-later
"""Sentinel sessions the earlier census lacked: RAW+JPEG, and a shot on a full card. No mod. Emulator only.

Writes only, one session per run: this is not proof of safety, and it selects no memory range.
"""
import argparse
import json
import os
from pathlib import Path

from tools.emulator.prepare.exr2 import MmioWindow

from . import two_boot
from .film_bracket_failure import filled_card
from .film_capture import shoot
from .first_start import hold, modes
from .power_cycle import run_to_halt, start_board
from .rec_sweep import navigate_to_film_row
from .sentinel_extended import WATCH_LIMIT, in_candidate
from .sentinel_probe import changed, fill

MEDIA = Path('reports/film-ui/lang/english3')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('raw', 'full'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    card = filled_card(1024 * 1024 * 1024, 400_000)[0] if args.mode == 'raw' else filled_card(0, 400_000)[0]
    rec = start_board((MEDIA / 'nand.bin').read_bytes(), (MEDIA / 'packet.txt').read_text(), args.output, card)
    board = rec.board
    report = dict(mode=args.mode, limits='Writes only, one session, no reads. Not proof of safety.', failure=None, stages=[])
    fill(board)

    def stage(name):
        report['stages'].append(dict(stage=name, modes=modes(board), rows=changed(board)))
        print(name, [row['changed_words'] for row in report['stages'][-1]['rows']], flush=True)

    board.run(150_000_000)
    stage('boot')
    board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=WATCH_LIMIT)
    try:
        if args.mode == 'raw':
            rec.open_menu()
            navigate_to_film_row(rec)
            for key in 'UP UP EXE_M DOWN DOWN EXE_M DISP_B DISP_B'.split():
                rec.tap(key, 0.8)
            stage('quality')
        hold(board, 2)
        shoot(rec)
        hold(board, 15)
        stage('shot')
        rec.capture('after')
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    try:
        rows = board.end_mmio_watch()
        hits = {}
        for row in rows:
            if row.operation.value == 'write' and in_candidate(row.value):
                key = (hex(row.address), hex(row.value))
                hits[key] = hits.get(key, 0) + 1
        report['mmio_rows'] = len(rows)
        report['candidate_values_written_to_mmio'] = [[*key, count] for key, count in sorted(hits.items())]
    except Exception as error:
        report['watch_error'] = f'{type(error).__name__}: {str(error)[:300]}'
    if report['failure'] is None:
        report['halt'] = run_to_halt(rec)
        stage('auto power-off')
    (args.output / 'sentinel.json').write_text(json.dumps(report, indent=1, default=str))
    print(report['failure'], report.get('halt', {}).get('kind'), report.get('mmio_rows'), len(report.get('candidate_values_written_to_mmio', [])))


if __name__ == '__main__':
    main()
