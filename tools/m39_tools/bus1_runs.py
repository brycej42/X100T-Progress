# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 Gate 1 comparison matrix: auto power-off (`--halt`) through bus1_probe.py, stock only (`--control`, no patches)
and with the mod, from fresh state (the default NAND and card) and from saved state (build7 media), after: boot only,
a menu opened and left, a shot, and a custom-setting recall (SELECT CUSTOM SETTING, C1). Each run's exit code is kept.
Emulator only; no camera.

Usage: python reports/m39_tools/bus1_runs.py [NAME ...]"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, 'src')
from x100t_dev.custom_run import OUT  # noqa: E402

SAVED = ('--media', str(OUT / 'build7'))
IDLE = 'WAIT1'
MENU = 'OPEN WAIT1 EXIT WAIT1'
RECALL = 'OPEN LEFT ROW2 RIGHT ROW15 EXE_M ROW0 EXE_M EXIT WAIT1'
STOCK = ('--control',)
RUNS = {
    'stock-fresh-boot': (*STOCK, '--drive', IDLE, '--shots', '0'),
    'stock-saved-boot': (*STOCK, *SAVED, '--drive', IDLE, '--shots', '0'),
    'mod-fresh-boot': ('--drive', IDLE, '--shots', '0'),
    'mod-saved-boot': (*SAVED, '--drive', IDLE, '--shots', '0'),
    'stock-saved-menu': (*STOCK, *SAVED, '--drive', MENU, '--shots', '0'),
    'stock-saved-shot': (*STOCK, *SAVED, '--drive', IDLE, '--shots', '1'),
    'stock-saved-recall': (*STOCK, *SAVED, '--drive', RECALL, '--shots', '0'),
    'mod-saved-recall-shot': (*SAVED, '--drive', RECALL, '--shots', '1'),
    # Rerun of stock-fresh-boot with the probe's backtrace at the unknown bus1 address and 0x96090c's entry.
    'stock-fresh-boot-trace': (*STOCK, '--drive', IDLE, '--shots', '0'),
    # Gate 1 confirmation: the same runs with fork_env.sh sourced (the fork emulator, as M37's runs were launched).
    'fork-stock-fresh-boot': (*STOCK, '--drive', IDLE, '--shots', '0'),
    'fork-mod-saved-recall-shot': (*SAVED, '--drive', RECALL, '--shots', '1'),
}


def one(name):
    output = OUT / ('m39-bus1-' + name)
    done = OUT / ('m39-bus1-' + name + '.exit')
    if done.exists():
        return name, None
    events = OUT / ('m39-bus1-' + name + '.events.jsonl')
    command = [sys.executable, '-X', 'faulthandler', 'reports/m39_tools/bus1_probe.py', str(events), '--',
               '--output', str(output), '--native', '--lamps', '--halt', *RUNS[name]]
    with open(OUT / ('m39-bus1-' + name + '.log'), 'w') as log:
        code = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=os.environ).returncode
    done.write_text(json.dumps(dict(exit_code=code, exit_hex='%#010x' % (code & 0xffffffff))))
    return name, code


def main():
    with ThreadPoolExecutor(2) as pool:
        for name, code in pool.map(one, sys.argv[1:] or list(RUNS)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
