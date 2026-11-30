# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 Gate 3: observe F03's r4 across its two calls, the two indirect call targets that block its callee-save audit
(0x9c52b4: blx [[0xcc1a40]+0x1618]; 0x415a0: blx [0xfff00004]), and every reader call site, in one stock session:
boot, menu walk, photo, playback. Read-only instruction observer (registers only); no RAM patch; no mod. Results are
observations of the paths this session took, not a bound over all executions. Emulator only. No camera."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
from x100t_dev import two_boot
from x100t_dev.film_capture import shoot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold
from x100t_dev.power_cycle import start_board
from x100t_dev.rec_sweep import leave_menu

F03_SET, F03_USE = 0x94d3a4, 0x94d3c0          # after `movt r4, #0x449c`; `mov r2, r4` before the reader call
INDIRECT = {0x9c52b4: 3, 0x9c52c0: 3, 0x415a0: 3}   # register holding the target


def main():
    from fujimod.emulator import registers as REG
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    calls = json.loads(Path('reports/m29-prov/table_copy.json').read_text())['reader_calls']
    sites = {int(c['site'], 16) for c in calls}
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    regs = [REG.R0, REG.R1, REG.R2, REG.R3, REG.R4, REG.LR]
    stage = ['boot']
    f03 = []
    targets = defaultdict(Counter)
    hits = defaultdict(list)

    def observe(cpu, core, pc):
        r = [cpu.reg_read(x) for x in regs]
        if pc in (F03_SET, F03_USE) and len(f03) < 200:
            f03.append(dict(pc=hex(pc), r4=hex(r[4]), stage=stage[0]))
        elif pc in INDIRECT:
            targets[hex(pc)][hex(r[INDIRECT[pc]])] += 1
        elif pc in sites and len(hits[hex(pc)]) < 20:
            hits[hex(pc)].append(dict(r1=hex(r[1]), r2=hex(r[2]), lr=hex(r[5] & ~1), stage=stage[0]))

    board.instruction_observer = observe
    for core in range(len(board.cpus)):
        board._native.instruction_points(core, sorted(sites | {F03_SET, F03_USE} | set(INDIRECT)))
    report = dict(failure=None)
    try:
        board.run(150_000_000)
        stage[0] = 'menu walk'
        rec.open_menu()
        for _ in range(40):
            rec.tap('DOWN', 0.5)
        leave_menu(rec)
        stage[0] = 'photo'
        hold(board, 2)
        shoot(rec)
        stage[0] = 'playback'
        rec.tap('K_PLAY', 4)
        for key in ['RIGHT', 'LEFT'] * 3:
            rec.tap(key, 1.5)
        rec.tap('K_PLAY', 3)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    report.update(f03=f03, indirect_targets={k: dict(v) for k, v in targets.items()}, reader_hits=dict(hits),
                  sites_hit=sorted(hits), sites_not_hit=sorted(hex(s) for s in sites if hex(s) not in hits))
    (args.output / 'trace.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], len(f03), report['indirect_targets'], len(report['sites_hit']), 'hit')


if __name__ == '__main__':
    main()
