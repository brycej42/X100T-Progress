# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 5: emulator check of callee-saved preservation for the callees that failed the M28 structural audit.

Stock-only session. Instruction points at every watched callee entry and at every return site (call site + 4); an
instruction observer reads r4-r11 and sp at entry (keyed by core and lr) and compares them when that core reaches the
matching return site. The native function watch could not be used: its `returned` record holds only (instructions, r0),
and with all return sites it crashed the emulator (exit 139, reports/m29-prov/watch-*-crash.out).
A difference is a counterexample on the observed path; agreement covers observed paths only and promotes nothing.
Writes OUT/trace.json. Emulator only; no camera."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from fujimod.emulator import registers as REG
from x100t_dev import two_boot
from x100t_dev.film_capture import shoot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold
from x100t_dev.power_cycle import start_board
from m29_tools.watch_session import call_sites, failing_callees

SAVED = [getattr(REG, 'R%d' % k) for k in range(4, 12)] + [REG.SP]
NAMES = ['r%d' % k for k in range(4, 12)] + ['sp']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    targets = set(failing_callees())
    returns = {s + 4 for s in call_sites(targets)}
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    pending = defaultdict(list)                  # (core, return address) -> [(callee, saved registers)]
    entries, compared, violations, unmatched = Counter(), Counter(), [], Counter()

    def observe(cpu, core, pc):
        if pc in targets:
            lr = cpu.reg_read(REG.LR) & ~1
            pending[core, lr].append((pc, [cpu.reg_read(r) for r in SAVED]))
            entries[pc] += 1
        if pc in returns:
            stack = pending.get((core, pc))
            if not stack:
                unmatched[pc] += 1
                return
            callee, before = stack.pop()
            after = [cpu.reg_read(r) for r in SAVED]
            compared[callee] += 1
            diff = [NAMES[k] for k in range(len(SAVED)) if before[k] != after[k]]
            if diff and len(violations) < 200:
                violations.append(dict(callee=hex(callee), return_site=hex(pc), core=core, registers=diff,
                                       before=[hex(before[NAMES.index(d)]) for d in diff], after=[hex(after[NAMES.index(d)]) for d in diff]))

    board.instruction_observer = observe
    points = sorted(targets | returns)
    for core in range(len(board.cpus)):
        board._native.instruction_points(core, points)
    report = dict(watched_callees=len(targets), return_sites=len(returns), failure=None, stages=[])
    try:
        board.run(150_000_000)
        report['stages'].append('boot')
        rec.open_menu()
        rec.tap('DISP_B', 1)
        rec.tap('DISP_B', 1)
        hold(board, 2)
        shoot(rec)
        report['stages'].append('photo')
        rec.tap('K_PLAY', 4)
        rec.tap('RIGHT', 1.5)
        rec.tap('K_PLAY', 3)
        report['stages'].append('playback')
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    report.update(callees_entered=len(entries), entries=sum(entries.values()), callees_compared=len(compared),
                  comparisons=sum(compared.values()), violations=violations, violation_count=len(violations),
                  violating_callees=sorted({v['callee'] for v in violations}), unmatched_returns=sum(unmatched.values()),
                  compared_by_callee={hex(k): v for k, v in sorted(compared.items())})
    (args.output / 'trace.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ('violations', 'compared_by_callee')}))


if __name__ == '__main__':
    main()
