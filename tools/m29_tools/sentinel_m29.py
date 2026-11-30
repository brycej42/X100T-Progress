# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 4: stock-only sentinel session over the retained candidate [0x4D0000, 0x600000).

Reuses src/x100t_dev/sentinel_probe.fill/changed (unchanged): the ranges are filled with 0xa55a5aa5 at the start of
boot, and every stage reports the words that no longer hold it. No adapter, no harness install (stock firmware only).
Stages: boot, photo, playback, card eject + reinsert, Wi-Fi button. Every MMIO write whose value lies in the retained
candidate (or its 0x40000000 alias) is kept. A stage the emulator refuses is recorded with its refusal, never worked
around. Language switching is NOT exercised here (no checked menu path in this harness); the table model of Gate 2
covers every language row statically. One session; not proof of safety. Writes OUT/sentinel.json. No camera."""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
from tools.emulator.prepare.exr2 import MmioWindow
from x100t_dev import two_boot
from tools.emulator.prepare.card import CardFiles
from x100t_dev.film_capture import shoot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold, modes
from x100t_dev.power_cycle import start_board
from x100t_dev import sentinel_probe

RETAINED = (0x4D0000, 0x600000)
WATCH_LIMIT = 12_000_000


def in_retained(value):
    physical = value & ~(1 << 30)
    return RETAINED[0] <= physical < RETAINED[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sentinel_probe.RANGES = (RETAINED,)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    report = dict(retained=[hex(v) for v in RETAINED], limits='Writes only, one session, English, no reads. Not proof of safety.',
                  stages=[], refusals=[])
    sentinel_probe.fill(board)

    def stage(name):
        rows = sentinel_probe.changed(board)
        report['stages'].append(dict(stage=name, modes=modes(board), rows=rows))
        print(name, [row['changed_words'] for row in rows], flush=True)

    def attempt(name, action):
        try:
            action()
            stage(name)
        except Exception as error:
            report['refusals'].append(dict(stage=name, error=f'{type(error).__name__}: {str(error)[:300]}'))
            print(name, 'refused', error, flush=True)
            return False
        return True

    board.run(150_000_000)
    stage('boot')
    board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=WATCH_LIMIT)

    def photo():
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)

    def playback():
        rec.tap('K_PLAY', 4)
        for key in 'RIGHT LEFT DISP_B DISP_B'.split():
            rec.tap(key, 1.5)
        rec.tap('K_PLAY', 3)

    def eject():
        card = CardFiles.for_board(board)
        board._native.card_contacts(card.name, False, False)
        hold(board, 3)
        board._native.card_contacts(card.name, True, True)
        hold(board, 5)

    def wifi():
        rec.tap('FUNCTION', 2)
        hold(board, 3)

    ok = attempt('photo', photo) and attempt('playback', playback)
    if ok:
        attempt('card eject and reinsert', eject)
        attempt('wifi button', wifi)
    try:
        rows = board.end_mmio_watch()
        hits = {}
        for row in rows:
            if row.operation.value == 'write' and in_retained(row.value):
                key = (hex(row.address), hex(row.value))
                hits[key] = hits.get(key, 0) + 1
        report.update(mmio_rows=len(rows), mmio_watch_full=len(rows) >= WATCH_LIMIT,
                      candidate_values_written_to_mmio=[[*k, c] for k, c in sorted(hits.items())])
    except Exception as error:
        report['watch_error'] = f'{type(error).__name__}: {str(error)[:300]}'
    (args.output / 'sentinel.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: report.get(k) for k in ('refusals', 'mmio_rows', 'candidate_values_written_to_mmio', 'watch_error')}))


if __name__ == '__main__':
    main()
