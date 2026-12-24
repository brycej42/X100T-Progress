# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 Track F (X100T_M80_VIGNETTE.md): the VIGNETTE cases M79 left unexercised, through the approved emulator and
runner (x100t_dev.launch, --native, current sources), each with its OFF twin, on the chart.

  ULTRAFINE and ULTRAFINE+RAW: M58's test control word (ULTRA1, x100t_fx_quality word 0; X100T_M58_JPEG_QUALITY.md)
  over FINE and FINE+RAW, as every ULTRAFINE run since M58;
  IMAGE SIZE: L 17:6, 2.35:1, 7:6, M 3:2, M 65:24, S 3:2, S 65:24 (picker rows 6, 7, 8, 9, 12, 18, 21).
The pass report is read at the M80 image's x100t_fx_vignette (reports/m80-prov/plan-m80 symbols).

Usage: python reports/m80_tools/vignette_runs.py native [--workers N]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run, size  # noqa: E402
from m79_tools.vignette_runs import GRADES, media, quality, vignette  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

PROV = DEV / 'reports/m80-prov/vignette'
SIZES = {'l176': 6, 'l235': 7, 'l76': 8, 'm32': 9, 'm6524': 12, 's32': 18, 's6524': 21}


def peek():
    PROV.mkdir(parents=True, exist_ok=True)
    symbols = json.loads((DEV / 'reports/m80-prov/plan-m80/plan.json').read_text())['symbols']
    path = PROV / 'peek.json'
    path.write_text(json.dumps([['0x5f2c00', '0x80'], [hex(symbols['x100t_fx_vignette']), '0x10']]) + '\n')
    return ('--peek', path)


def jobs(stage):
    if stage != 'native':
        raise SystemExit('unknown stage ' + stage)
    chart = (*media(), '--chart', *peek())
    out = []
    for g in (0, 3):
        out.append((f'm80-v-ultra-{GRADES[g]}', (*chart, '--drive', text(quality(0) + ['ULTRA1'] + vignette(g)))))
        out.append((f'm80-v-ultraraw-{GRADES[g]}', (*chart, '--drive', text(quality(2) + ['ULTRA1'] + vignette(g)))))
        for name, row in SIZES.items():
            out.append((f'm80-v-{name}-{GRADES[g]}', (*chart, '--drive', text(size(row) + vignette(g)))))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
