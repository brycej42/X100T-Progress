# SPDX-License-Identifier: GPL-2.0-or-later
"""M43: the M38 shutdown-crash drives (`full`, `visible`) with the local code_buffer_commit correction, each under
M42's av_wrap.py fault recorder, on the approved fork through x100t_dev.launch. run.json records the corrected
runtime (emulator hash and the correction's source hash). Emulator only; no camera.

Usage: python reports/m43_tools/crash_fixed_runs.py [visible] [full]"""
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
    stem = 'm43-crash-fixed3-' + name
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
    for n in sys.argv[1:] or ['visible', 'full']:
        one(n)
