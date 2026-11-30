# SPDX-License-Identifier: GPL-2.0-or-later
"""The canonical emulator launcher (M40). Verifies the approved FujiMod emulator in this process (importing x100t_dev
does it), then runs the requested Python target in a child process whose PYTHONPATH starts with the fork's bindings,
records the launch and returns the child's exit status unchanged (a native crash's 0xC0000005 included).

    python -m x100t_dev.launch [--log DIR] -- -m x100t_dev.still_effects --output ... (any python arguments)

`x100t-run.sh` at the workspace's .tools/x100t-dev sources env.sh and fork_env.sh in its own shell and then runs this
module, so a fresh shell needs no manual setup. The child verifies the emulator again when it imports x100t_dev.

Each launch writes one JSON record to the log directory (default reports/launch-log): the verified emulator path, size
and complete SHA-256, the argument list, the working directory, start and end times and the exit status."""
import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

from . import emulator_identity as I

DEV = I.DEV
DEFAULT_LOG = DEV / 'reports/launch-log'


def child_environment(base=None):
    env = dict(os.environ if base is None else base)
    paths = [p for p in env.get('PYTHONPATH', '').split(os.pathsep) if p and Path(p).resolve() != I.FORK_BINDINGS.resolve()]
    env['PYTHONPATH'] = os.pathsep.join([str(I.FORK_BINDINGS), str(DEV / 'src')] + paths)
    env['X100T_EMULATOR_SHA256'] = I.identity()['sha256']
    return env


def run(arguments, log_dir=DEFAULT_LOG, cwd=None):
    """Run `python <arguments>` under the verified emulator; returns (exit status, record path)."""
    record = dict(emulator=I.select(), python=sys.executable, arguments=list(arguments), cwd=str(cwd or os.getcwd()),
                  started=datetime.datetime.now().astimezone().isoformat(timespec='seconds'))
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / ('%s-%d.json' % (datetime.datetime.now().strftime('%Y%m%dT%H%M%S%f'), os.getpid()))
    path.write_text(json.dumps(dict(record, status='running'), indent=1))
    code = subprocess.run([sys.executable, *arguments], env=child_environment(), cwd=cwd).returncode
    code &= 0xFFFFFFFF if os.name == 'nt' else -1    # Windows: the unsigned 32-bit status (subprocess may report it signed)
    record.update(ended=datetime.datetime.now().astimezone().isoformat(timespec='seconds'), exit_code=code,
                  exit_hex='%#010x' % (code & 0xffffffff), status='finished')
    path.write_text(json.dumps(record, indent=1))
    return code, path


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if '--' not in argv:
        raise SystemExit('usage: python -m x100t_dev.launch [--log DIR] -- <python arguments>')
    split = argv.index('--')
    parser = argparse.ArgumentParser(prog='x100t_dev.launch')
    parser.add_argument('--log', type=Path, default=DEFAULT_LOG)
    options = parser.parse_args(argv[:split])
    code, _ = run(argv[split + 1:], options.log)
    return code


def exit_status(code):
    """Windows statuses above 0x7FFFFFFF (0xC0000005, an access violation) do not fit sys.exit's C int; the same
    32-bit status is passed as its signed value, so the caller sees exactly the child's status."""
    return code - (1 << 32) if os.name == 'nt' and code > 0x7FFFFFFF else code


if __name__ == '__main__':
    sys.exit(exit_status(main()))
