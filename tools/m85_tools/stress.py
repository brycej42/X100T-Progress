# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 8 (X100T_M85_TASK_STACK.md, section "Repeated cycles"): per approved stack run, the mod's own counters
after the run (run.json "state", read once after the run; nothing is fed back): passes entered and exited, scratch lease
acquires, releases and skips (a skip is an allocation the mod could not take), still-pass starts, begins and submits,
burst-frame skips, the JPEGs written, the runner's failure and the task-27 high-water from stack_runs.py measure.

Balanced counters (entered == exited, acquires == releases) and zero skips over repeated cycles are the leak and
allocation-failure checks available in the approved emulator. Ready-wait (a private upstream change's main_ui measure), UI response time
and host memory growth are not measured by these runs.

    python reports/m85_tools/stress.py         (-> reports/m85-prov/stress/summary.json)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402  (installs the write guard)

RUNS = DEV / 'reports/custom-run'
KEYS = ('entered', 'exited', 'lease_acquires', 'lease_releases', 'lease_skips', 'starts', 'begins', 'submits', 'skipped',
        'repeats', 'runs')


def main():
    high = json.loads((PROV / 'stack' / 'high-water.json').read_text())['high_water']
    out = {}
    for d in sorted(RUNS.glob('m85-stk-*')):
        if not d.is_dir() or not (d / 'run.json').exists():
            continue
        name = d.name[len('m85-stk-'):]
        r = json.loads((d / 'run.json').read_text())
        state = r.get('state') or {}
        row = {k: state.get(k) for k in KEYS}
        row.update(failure=r.get('failure'), jpegs=len(r.get('photos') or []), passes=len(r.get('passes') or []),
                   code_bytes=r.get('code_bytes'), task27_used=(high.get(name) or {}).get('owner', {}).get('used'),
                   balanced=state.get('entered') == state.get('exited') and state.get('lease_acquires') == state.get('lease_releases'))
        out[name] = row
    target = PROV / 'stress' / 'summary.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for name, row in out.items():
        print(f"{name:14s} jpegs {row['jpegs']:2d} passes {row['passes']:2d} entered/exited {row['entered']}/{row['exited']} "
              f"lease {row['lease_acquires']}/{row['lease_releases']} skips {row['lease_skips']} starts {row['starts']} "
              f"task27 {row['task27_used']} image {row['code_bytes']} {'FAIL ' + str(row['failure'])[:60] if row['failure'] else ''}")


if __name__ == '__main__':
    main()
