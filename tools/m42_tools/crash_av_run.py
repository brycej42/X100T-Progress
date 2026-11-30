# SPDX-License-Identifier: GPL-2.0-or-later
"""M42: the M40 shutdown-crash reproducer (M38 drive `full`, unchanged), run under av_wrap.py, which records every
access violation that is not Unicorn's code-buffer commit at the moment it happens. One run on the approved fork,
through x100t_dev.launch. Optional second name: the `no-recall` control, which completes. Emulator only; no camera.

Usage: python reports/m42_tools/crash_av_run.py [full] [no-recall]"""
import json
import os
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m38_tools.crash_runs import VARIANTS  # noqa: E402
from x100t_dev.custom_run import OUT, text  # noqa: E402

LOG = DEV / 'reports/launch-log'


def one(name):
    card, keys, extra = VARIANTS[name]
    stem = 'm42-crash-fixed-' + name
    if (OUT / (stem + '.exit')).exists():
        raise SystemExit('refusing to rerun ' + stem)
    probe = ['-X', 'faulthandler', str(DEV / 'reports/m42_tools/av_wrap.py'), str(OUT / (stem + '.av.jsonl')),
             str(DEV / 'reports/m40_tools/crash_probe.py'), '--output', str(OUT / stem), '--native',
             '--media', str(OUT / 'build7'), '--lamps', '--recipe-card', card, '--drive', text(keys), '--halt', *extra]
    with open(OUT / (stem + '.log'), 'w') as log:
        code = subprocess.run([sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', *probe],
                              stdout=log, stderr=subprocess.STDOUT, env=os.environ, cwd=DEV).returncode
    code &= 0xFFFFFFFF
    (OUT / (stem + '.exit')).write_text(json.dumps(dict(exit_code=code, exit_hex='%#010x' % code)))
    print(name, '%#010x' % code, flush=True)


if __name__ == '__main__':
    for n in sys.argv[1:] or ['full']:
        one(n)
