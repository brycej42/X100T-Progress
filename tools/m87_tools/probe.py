# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 probe runs (copied from M85's probe.py, from M84): a recorded run's own arguments with a replacement drive, under the write guard, so a route can be
inspected screen by screen. Outputs reports/custom-run/m87-probe-NAME.

    python reports/m87_tools/probe.py NAME SOURCE_RUN "DRIVE" [KEY=VALUE ...] [--flag=value ...]
    (KEY=VALUE: environment overrides, SCAN=1 adds the scanout-state recorder; --flag=value: appended flags, which win over
    the recorded ones)"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV  # noqa: E402  (installs the guard)
from m82_tools.thumb_qual import argv  # noqa: E402  (pure: arguments -> flags)

RUNS = DEV / 'reports/custom-run'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB')


def launch(name, flags, env_extra=None):
    """One approved-runner run into reports/custom-run/NAME (an M87 name), log and exit beside it."""
    if not name.startswith('m87-'):
        raise SystemExit('M87 runs are named m87-*')
    output = RUNS / name
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    env_extra = dict(env_extra or {})
    # SCAN=1: the same runner through scan_run.py, which also records each SHOW's scanout metadata (passive)
    target = [str(DEV / 'reports/m87_tools/scan_run.py')] if env_extra.pop('SCAN', None) == '1' else ['-m', 'x100t_dev.still_effects']
    env.update(env_extra)
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(DEV / 'reports/launch-log'), '--', *target,
               '--output', str(output), *map(str, flags)]
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return code


def recorded(source):
    arguments = dict(json.loads((RUNS / source / 'run.json').read_text())['arguments'])
    arguments.pop('drive', None)
    return arguments


def main():
    name, source, drive, *rest = sys.argv[1:]
    extra = sum((p.split('=', 1) for p in rest if p.startswith('--')), [])
    pairs = dict(p.split('=', 1) for p in rest if not p.startswith('--'))
    flags = argv(recorded(source)) + ['--drive', drive] + extra
    print(name, launch('m87-probe-' + name, flags, pairs))


if __name__ == '__main__':
    main()
