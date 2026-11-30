# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 Gate 2 run plan: the M38 four-condition reproducer and its one-element removals, on the approved fork only (every
run goes through x100t_dev.launch, which verifies the emulator and records the launch), each with crash_probe.py's
read-only dump of the candidate region at the start of power-off. The drives are M38's (reports/m38_tools/crash_runs.py,
imported, unchanged). Emulator only; no camera.

Usage: python reports/m40_tools/crash_runs.py [NAME ...]"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m38_tools.crash_runs import VARIANTS  # noqa: E402
from x100t_dev.custom_run import OUT, text  # noqa: E402

LOG = DEV / 'reports/launch-log'


def one(name):
    card, keys, extra = VARIANTS[name]
    output = OUT / ('m40-crash-' + name)
    if (OUT / ('m40-crash-' + name + '.exit')).exists():
        return name, None
    arguments = ['-X', 'faulthandler', str(DEV / 'reports/m40_tools/crash_probe.py'), '--output', str(output), '--native',
                 '--media', str(OUT / 'build7'), '--lamps', '--recipe-card', card, '--drive', text(keys), '--halt', *extra]
    with open(OUT / ('m40-crash-' + name + '.log'), 'w') as log:
        code = subprocess.run([sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', *arguments],
                              stdout=log, stderr=subprocess.STDOUT, env=os.environ, cwd=DEV).returncode
    code &= 0xFFFFFFFF
    (OUT / ('m40-crash-' + name + '.exit')).write_text(json.dumps(dict(exit_code=code, exit_hex='%#010x' % code)))
    return name, code


def main():
    with ThreadPoolExecutor(2) as pool:
        for name, code in pool.map(one, sys.argv[1:] or list(VARIANTS)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
