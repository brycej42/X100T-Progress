# SPDX-License-Identifier: GPL-2.0-or-later
"""M48 investigation: which stock routines run when SET-UP > RESET > SHOOTING MENU RESET is confirmed with OK in
stock's dialog. Stock firmware only (no mod), the function tracer of x100t_dev.menu_trace over the menu code.
Emulated RAM only; no camera.
Usage: python reports/m48_tools/reset_probe.py --output DIR"""
import argparse
import collections
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev.function_tracer import COUNT, ROWS, FunctionTracer  # noqa: E402
from x100t_dev.menu_trace import MEDIA  # noqa: E402
from x100t_dev.power_cycle import start_board  # noqa: E402
from x100t_dev.still_effects import u32  # noqa: E402

RANGES = ((0x8a0400, 0x910000), (0xf40000, 0x10a0000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cancel', action='store_true', help='confirm CANCEL instead of OK')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = start_board((MEDIA / 'nand.bin').read_bytes(), (MEDIA / 'packet.txt').read_text(), args.output,
                      (MEDIA / 'card.bin').read_bytes())
    board = rec.board
    board.run(150_000_000)
    rec.open_menu()
    for key in ['LEFT'] + ['DOWN'] * 5 + ['RIGHT'] + ['DOWN'] * 3:
        rec.tap(key, 0.6)
    rec.capture('row')
    rec.tap('EXE_M', 0.8)
    rec.capture('popup')
    rec.tap('EXE_M', 0.8)
    rec.capture('dialog')
    if not args.cancel:
        rec.tap('UP', 0.6)
    rec.capture('choice')
    tracer = FunctionTracer(board, RANGES)
    report = dict(hooks=tracer.install())
    tracer.arm()
    rec.tap('EXE_M', 1.5)
    count = min(u32(board, COUNT), ROWS)
    tracer.stop()
    rec.capture('after')
    rows = tracer.rows(count)
    order, seen = [], collections.Counter()
    for entry, r0, r1, caller in rows:
        if entry not in seen:
            order.append([hex(entry), hex(r0), hex(r1), hex(caller)])
        seen[entry] += 1
    report.update(count=count, first_calls=order, counts={hex(k): v for k, v in seen.most_common()})
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(count, len(order))


if __name__ == '__main__':
    main()
