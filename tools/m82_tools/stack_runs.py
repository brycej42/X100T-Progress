# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track E (X100T_M82_STACK_MEASUREMENTS.md): dynamic stack and lease marks of the still pass with M81's verified
instrumentation (X100T_FX_DEFINES=X100T_PIPELINE_MEMORY: stack pointer at entry and the lowest sampled at every stage
boundary, x100t_fx_pipeline), now with SMOOTH SKIN chosen natively (no X100T_SMOOTH_SKIN_LEVEL), through the approved
emulator and runner. Compared with the static bounds of reports/m82_tools/stack_static.py.
    python reports/m82_tools/stack_runs.py [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS, LOG, keys  # noqa: E402
from m79_tools.vignette_runs import EVERY, media, quality, vignette  # noqa: E402
from x100t_dev.custom_run import smooth_skin, text  # noqa: E402


PROV = DEV / 'reports/m82-prov/stack'


def peek():
    """x100t_fx_pipeline, x100t_fx_skin and x100t_fx at their addresses in this instrumented M82 image (built here
    with the same defines the runs use). Written to M82's own provenance, never to M81's."""
    import json
    os.environ['X100T_FX_DEFINES'] = 'X100T_PIPELINE_MEMORY'
    os.environ.pop('X100T_SMOOTH_SKIN_LEVEL', None)
    from x100t_dev import still_effects
    _, s = still_effects.build()
    PROV.mkdir(parents=True, exist_ok=True)
    f = PROV / 'peek-pipeline.json'
    f.write_text(json.dumps([[hex(s['x100t_fx_pipeline']), '0x48'], [hex(s['x100t_fx_skin']), '0x10'],
                             [hex(s['x100t_fx']), '0x200']]) + '\n')
    return ('--peek', f)


def jobs():
    p = peek()
    every = keys(EVERY).split() + vignette(3) + smooth_skin(2)
    return [('m82-st-every-l32', (*media(), '--chart', *p, '--drive', text(quality(0) + every))),
            ('m82-st-skin-l32', (*media(), '--chart', *p, '--drive', text(quality(0) + smooth_skin(2))))]


def run(job):
    name, arguments = job
    env = {k: v for k, v in os.environ.items() if k != 'X100T_SMOOTH_SKIN_LEVEL'}
    env['X100T_FX_DEFINES'] = 'X100T_PIPELINE_MEMORY'
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(RUNS / name), '--native', *map(str, arguments)]
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs()):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
