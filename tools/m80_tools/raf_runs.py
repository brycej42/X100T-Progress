# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 Track A (X100T_M80_RAF_COMPATIBILITY.md): FINE+RAW captures at every IMAGE SIZE row that matters for the RAF,
through the approved emulator and runner (x100t_dev.launch, --native, current sources), every setting by native keys.

The IMAGE SIZE picker (fx_menu.size_choices) lists, per size letter L / M / S, the stock 3:2, 16:9 and 1:1 rows and then
the added ratios in SIZE_RATIOS order (65:24, 4:3, 5:4, 17:6, 2.35:1, 7:6), so L rows are 0-8, M rows 9-17, S rows
18-26. IMAGE QUALITY picker row 2 is FINE+RAW (m79_tools.vignette_runs.quality).

Usage: python reports/m80_tools/raf_runs.py STAGE [--workers N]
  rows   L 3:2, L 16:9, L 1:1, L 65:24, L 4:3, L 5:4 at FINE+RAW on the chart"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run, size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

ROWS = {'l32': 0, 'l169': 1, 'l11': 2, 'l6524': 3, 'l43': 4, 'l54': 5}
FINE_RAW = 2


def jobs(stage):
    if stage == 'rows':
        return [(f'm80-raf-{name}', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(row))))
                for name, row in ROWS.items()]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
