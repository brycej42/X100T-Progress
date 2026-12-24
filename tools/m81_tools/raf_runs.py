# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track B (X100T_M81_RAF_GEOMETRY.md): FINE+RAW captures through the approved emulator and runner, every action by
native keys, with the M81 RAF geometry writer and playback hooks installed (X100T_RAF_GEOMETRY=1, X100T_PLAYBACK=1:
the plan-m81 image). The writer's report (x100t_raf_report: calls, rewrites, last refusal, last crop) and the shape
report are read after the run (--peek).

    python reports/m81_tools/raf_runs.py STAGE [--workers N]
      shots   L 65:24, 17:6, 2.35:1 (rewritten), L 3:2, 4:3, 7:6 and M 65:24, S 17:6"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import subprocess
from m47_tools.runs import LOG, RUNS, size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from m80_tools.playback_runs import ROWS, FINE_RAW  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

PEEK_FILE = DEV / 'reports/m81-prov/raf/peek.json'


def peek():
    symbols = json.loads((DEV / 'reports/m81-prov/plan-m81/plan.json').read_text())['symbols']
    PEEK_FILE.parent.mkdir(parents=True, exist_ok=True)
    PEEK_FILE.write_text(json.dumps([[hex(symbols['x100t_raf_report']), '0x18'],
                                     [hex(symbols['x100t_shape_report']), '0x20']]) + '\n')
    return ('--peek', PEEK_FILE)


def jobs(stage):
    if stage == 'shots':
        return [(f'm81-raf-{n}', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(ROWS[n])), *peek()), '1')
                for n in ('l6524', 'l176', 'l235', 'l32', 'l43', 'l76', 'm6524', 's176')]
    if stage == 'stock169':      # control: stock L 16:9 FINE+RAW (stock writes its own letterboxed RAFData)
        return [('m81-raf-l169', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(ROWS['l169'])), *peek()), '1')]
    if stage == 'convert':
        # FINE+RAW, then playback > RAW CONVERSION (the menu's first row) > Q develops AS SHOT > MENU/OK; with the RAF
        # geometry writer (g) and without it (s, stock RAFData)
        between = 'K_PLAY WAIT3 EXE_M WAIT1 SHOW EXE_M WAIT3 SHOW K_Q WAIT2 SHOW EXE_M WAIT10 SHOW WAIT10 SHOW'
        out = []
        for n in ('l6524', 'l176', 'l235', 'l32'):
            for tag, geometry in (('g', '1'), ('s', '0')):
                out.append((f'm81-rafc-{tag}-{n}', (*media(), '--chart', '--drive', text(quality(FINE_RAW) + size(ROWS[n])),
                            '--between', between, *peek()), geometry))
        return out
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    os.environ['X100T_PLAYBACK'] = '1'

    def one(job):
        name, arguments, geometry = job
        env = dict(os.environ, X100T_RAF_GEOMETRY=geometry)
        command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
                   '--output', str(RUNS / name), '--native', *map(str, arguments)]
        with open(RUNS / f'{name}.log', 'w') as log:
            code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
        (RUNS / f'{name}.exit').write_text(f'{code}\n')
        return name, code
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(one, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
