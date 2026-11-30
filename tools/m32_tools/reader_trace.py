# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 Gate 2: which NAND reader calls write the blocks that border the candidate ([0x4B0000,0x4D0000) and
[0x640000,0x660000), seen as device writes with no PC). Stock firmware only; read-only instruction observer.

At each of the 24 reader call sites and at the reader entry 0x94cc64, r0-r3 and lr are recorded (r2 = destination,
r1 = blocks at the wrapper 0x94cd3c and the reader). A RAM write watch over [0x4AF000,0x661000) runs alongside, so record
order ties a destination to its device write. Boot, then a language change and restore (the checked route of
scenarios_full). Emulator only. No camera."""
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

READER, WRAPPER = 0x94cc64, 0x94cd3c
WATCH = [(0x4AF000, 0x661000)]


def sites():
    calls = json.loads(Path('reports/m29-prov/table_copy.json').read_text())['reader_calls']
    return {int(c['site'], 16): int(c['callee'], 16) for c in calls}


def main():
    from fujimod.emulator import registers as REG
    from m32_tools import scenarios_full as F
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    call_sites = sites()
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    hits = []
    regs = (REG.R0, REG.R1, REG.R2, REG.R3, REG.LR)

    def observe(cpu, core, pc):
        if len(hits) < 5000:
            r = [cpu.reg_read(x) for x in regs]
            hits.append(dict(pc=hex(pc), core=core, kind='reader' if pc == READER else 'site',
                             r0=hex(r[0]), r1=hex(r[1]), r2=hex(r[2]), r3=hex(r[3]), lr=hex(r[4] & ~1), stage=stage[0]))

    stage = ['boot']
    board.instruction_observer = observe
    for core in range(len(board.cpus)):
        board._native.instruction_points(core, sorted(set(call_sites) | {READER}))
    native = board._native
    native.memory_watch_begin(WATCH, limit=200_000)
    report = dict(watch=[[hex(a), hex(b)] for a, b in WATCH], failure=None, writes=[])

    def drain():
        state = native.memory_watch_state()
        for r in state['records']:
            if not r['source'].endswith('read'):
                report['writes'].append(dict(stage=stage[0], source=r['source'], physical=hex(r['physical']), size=r['size']))
        native.memory_watch_end()
        native.memory_watch_begin(WATCH, limit=200_000)

    try:
        board.run(150_000_000)
        drain()
        rec.open_menu()
        from x100t_dev.rec_sweep import leave_menu
        leave_menu(rec)
        stage[0] = 'language change'
        rec.open_menu()
        rec.tap('LEFT', 0.8)
        from x100t_dev.still_effects import to_row
        to_row(rec, F.SETUP_TAB_ROW)
        rec.tap('RIGHT', 0.8)
        to_row(rec, F.LANGUAGE_ROW)
        rec.tap('EXE_M', 1.5)
        rec.tap('DOWN', 0.8)
        rec.tap('EXE_M', 3)
        drain()
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    report['hits'] = hits
    (args.output / 'trace.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], len(hits), len(report['writes']))


if __name__ == '__main__':
    main()
