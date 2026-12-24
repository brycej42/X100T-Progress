# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track E (X100T_M81_PIPELINE_MEMORY.md): the still pass's memory measured as it runs, through the approved
emulator and runner, every action by native keys. Development build: X100T_FX_DEFINES=X100T_PIPELINE_MEMORY (the
lease's high-water mark and stack samples at every stage boundary, x100t_fx_pipeline) and X100T_SMOOTH_SKIN_LEVEL=2.
Every effect on (grain STRONG LARGE, halation STRONG WARM MEDIUM, Color Chrome and FX Blue STRONG, clarity +3,
VIGNETTE STRONG, SMOOTH SKIN STRONG), at L 3:2 FINE, L 65:24 FINE, L 3:2 FINE+RAW (preview and main passes) and
ULTRAFINE; and every effect off.
    python reports/m81_tools/pipeline_runs.py [--workers N]"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS, LOG, keys, size  # noqa: E402
from m80_tools.playback_runs import ROWS  # noqa: E402
from m79_tools.vignette_runs import EVERY, media, quality, vignette  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

PROV = DEV / 'reports/m81-prov/pipeline'


def peek():
    s = json.loads((DEV / 'reports/m81-prov/plan-pipe/plan.json').read_text())['symbols']
    PROV.mkdir(parents=True, exist_ok=True)
    f = PROV / 'peek.json'
    f.write_text(json.dumps([[hex(s['x100t_fx_pipeline']), '0x48'], [hex(s['x100t_fx_skin']), '0x10'],
                             [hex(s['x100t_fx']), '0x200']]) + '\n')
    return ('--peek', f)


def jobs():
    p = peek()
    every = keys(EVERY).split() + vignette(3)
    return [('m81-pipe2-every-l32', (*media(), '--chart', *p, '--drive', text(quality(0) + every))),
            ('m81-pipe2-every-l6524', (*media(), '--chart', *p, '--drive', text(quality(0) + size(ROWS['l6524']) + every))),
            ('m81-pipe2-every-fineraw', (*media(), '--chart', *p, '--drive', text(quality(2) + every))),
            ('m81-pipe2-every-ultra', (*media(), '--chart', *p, '--drive', text(quality(0) + ['ULTRA1'] + every))),
            ('m81-pipe2-off-l32', (*media(), '--chart', *p, '--drive', text(quality(0))))]


def run(job):
    name, arguments = job
    env = dict(os.environ, X100T_FX_DEFINES='X100T_PIPELINE_MEMORY', X100T_SMOOTH_SKIN_LEVEL='2')
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(RUNS / name), '--native', *map(str, arguments)]
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs()):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
