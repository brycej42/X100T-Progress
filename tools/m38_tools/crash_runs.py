# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 4 run plan: bisect the M37 power-off access violation. Each variant runs through halt_probe.py (still_effects
with a traced power-off loop) under `python -X faulthandler`, and its exit code is recorded. Variants drop one element
of the M37 route at a time (the saved change, the recall, the shot, the hidden film) and add the no-mod control.

Usage: python reports/m38_tools/crash_runs.py PREFIX [NAME ...]   (PREFIX m38-crash- before the icon fix, m38-crash-fixed-
after it). Emulator only; no camera."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, 'src')
sys.path.insert(0, 'reports')
from m37_tools.gate1_runs import EDIT, LEAVE, LEAVE_SAVE, recall  # noqa: E402
from x100t_dev.custom_run import OUT, text  # noqa: E402

M37 = 'reports/m37-prov/cards/'
W = ('--media', OUT / 'build7', '--lamps', '--native')
CHANGE = EDIT(0) + ['UP', 'WAIT1', 'SHOW', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + LEAVE_SAVE
KEEP = EDIT(0) + ['EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + LEAVE
HIDE, SHOW = M37 + 'norecipe-hide-velvia.json', M37 + 'norecipe-unhidden.json'
VARIANTS = {
    'full': (HIDE, CHANGE + recall(1), ()),                       # the M37 route
    'no-recall': (HIDE, CHANGE, ()),
    'no-shot': (HIDE, CHANGE + recall(1), ('--shots', '0')),
    'no-change': (HIDE, KEEP + recall(1), ()),
    'visible': (SHOW, CHANGE + recall(1), ()),                    # nothing hidden
    'control': (HIDE, CHANGE + recall(1), ('--control',)),        # no mod
}


def one(prefix, name):
    card, keys, extra = VARIANTS[name]
    output = OUT / (prefix + name)
    if (output / 'run.json').exists() or (OUT / (prefix + name + '.exit')).exists():
        return name, None
    trace = OUT / (prefix + name + '.trace.jsonl')
    arguments = [*W, '--recipe-card', card, '--drive', text(keys), '--halt', '--save-media', *extra]
    command = [sys.executable, '-X', 'faulthandler', 'reports/m38_tools/halt_probe.py', str(trace), '--',
               '--output', str(output), *map(str, arguments)]
    with open(OUT / (prefix + name + '.log'), 'w') as log:
        code = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=os.environ).returncode
    (OUT / (prefix + name + '.exit')).write_text(json.dumps(dict(exit_code=code, exit_hex='%#010x' % (code & 0xffffffff))))
    return name, code


def main():
    prefix, names = sys.argv[1], sys.argv[2:] or list(VARIANTS)
    with ThreadPoolExecutor(2) as pool:
        for name, code in pool.map(lambda n: one(prefix, n), names):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
