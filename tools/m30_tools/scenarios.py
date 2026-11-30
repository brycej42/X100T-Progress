# SPDX-License-Identifier: GPL-2.0-or-later
"""M30 Gates 2-3: stock-only scenario session with a RAM write watch over the retained candidate and an MMIO watch that
captures the writer of every register write whose value lies in the candidate (or its 0x40000000 alias).

Stock firmware only. The memory watch covers RETAINED [0x4D0000,0x600000) and is drained after every stage, so writes
made before a refusal (card eject drops the modeled supply) are kept. Stages, in order of risk: boot, photo (SD write),
playback, film bracket, movie, card eject. A stage the emulator refuses is recorded with its refusal and the session
stops there. NOT-EXERCISED here (no checked input path in this harness): language change, Wi-Fi button. One session;
absence of a write is not proof. Writes OUT/scenarios.json. Emulator only; no camera."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow
from x100t_dev import two_boot
from x100t_dev.film_capture import shoot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold, modes
from x100t_dev.power_cycle import start_board
from m29_tools.regions import RETAINED

WATCH_LIMIT = 8_000_000


def in_retained(v):
    p = v & ~(1 << 30)
    return RETAINED[0] <= p < RETAINED[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    report = dict(retained=[hex(v) for v in RETAINED], stages=[], refused=None,
                  not_exercised=['language change: no checked menu path in this harness; all 35 language rows are modeled statically (Gate 1)',
                                 'Wi-Fi button: no checked body input in this harness (FUNCTION key unmapped)'])
    native = board._native
    native.memory_watch_begin([RETAINED], limit=2_000_000)
    mmio = defaultdict(Counter)

    def drain(name):
        state = native.memory_watch_state()
        writes = Counter()
        for r in state['records']:
            if not r['source'].endswith('read'):
                writes['%s %s' % (r['source'], hex(r['physical'] & ~0xFFF))] += r['size']
        native.memory_watch_end()
        native.memory_watch_begin([RETAINED], limit=2_000_000)
        report['stages'].append(dict(stage=name, modes=modes(board), violation=state['violation'],
                                     watched_records=len(state['records']), write_pages=dict(writes)))
        print(name, dict(writes), flush=True)

    def stage(name, action):
        board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=WATCH_LIMIT)
        failure = None
        try:
            action()
        except Exception as error:
            failure = f'{type(error).__name__}: {str(error)[:300]}'
        try:
            for row in board.end_mmio_watch():
                if row.operation.value == 'write' and in_retained(row.value):
                    mmio[(hex(row.address), hex(row.value))][hex(row.pc)] += 1
        except Exception as error:
            report.setdefault('mmio_errors', []).append(f'{name}: {type(error).__name__}: {str(error)[:200]}')
        try:
            drain(name)
        except Exception as error:
            report.setdefault('drain_errors', []).append(f'{name}: {type(error).__name__}: {str(error)[:200]}')
        if failure:
            report['refused'] = dict(stage=name, error=failure)
            return False
        return True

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

    def bracket():
        for key in 'DRIVE DOWN DOWN DOWN DOWN EXE_M'.split():
            rec.tap(key, 0.8)
        shoot(rec)
        hold(board, 20)
        for key in 'DRIVE UP UP UP UP EXE_M'.split():
            rec.tap(key, 0.8)

    def movie():
        for key in ['DRIVE'] + ['DOWN'] * 8 + ['EXE_M']:
            rec.tap(key, 0.8)
        report['movie_modes'] = modes(board)
        rec.tap('S2', 1)
        hold(board, 4)
        rec.tap('S2', 1)
        hold(board, 4)

    def eject():
        card = CardFiles.for_board(board)
        native.card_contacts(card.name, False, False)
        hold(board, 3)

    ok = True
    board.run(150_000_000)
    drain('boot')
    for name, action in (('photo', photo), ('playback', playback), ('film bracket', bracket), ('movie', movie),
                         ('card eject', eject)):
        if ok:
            ok = stage(name, action)
    report['candidate_valued_mmio_writes'] = [dict(register=a, value=v, writers=dict(w)) for (a, v), w in sorted(mmio.items())]
    report['retained_write_bytes'] = sum(sum(s['write_pages'].values()) for s in report['stages'])
    (args.output / 'scenarios.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: report[k] for k in ('refused', 'retained_write_bytes')}), len(report['candidate_valued_mmio_writes']))


if __name__ == '__main__':
    main()
