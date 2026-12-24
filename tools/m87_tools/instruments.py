# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 14 (X100T_M87_MEMORY_INSTRUMENTATION.md): strict readers for this project's memory and task measurements.

Upstream found its memory soak had passed for days while its ledger read nothing (a private upstream change, Christopher
Rudmin). The audit of our own readers found the same shape twice: m85_tools/stress.py calls a run balanced when both
counters are absent (None == None) or when no pass ran at all (0 == 0), and an interrupt-stack window that was never read
(all zero) gave a high water of 0. Every reader here raises Unmeasured when the data cannot support the number; a caller
must report that, never a zero.

    python reports/m87_tools/instruments.py      re-reads M85's and M87's stored runs strictly -> m87-prov/instruments/audit.json"""
import json
import sys
from pathlib import Path

LIMIT = 327_680


class Unmeasured(Exception):
    """The stored data does not support this measurement."""


def counters(state, names):
    if not isinstance(state, dict) or not state:
        raise Unmeasured('no counter snapshot')
    out = {}
    for name in names:
        if name not in state:
            raise Unmeasured(f'counter {name} is missing')
        value = state[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise Unmeasured(f'counter {name} is {value!r}, not a number')
        if not 0 <= value < 0x80000000:
            raise Unmeasured(f'counter {name} = {value:#x} is not a count')
        out[name] = value
    return out


def balance(run, passes=1):
    """True when every pass left and every lease was returned, in a finished run with at least `passes` passes."""
    if run.get('failure') or run.get('error'):
        raise Unmeasured(f"the run failed: {str(run.get('failure') or run.get('error'))[:80]}")
    c = counters(run.get('state'), ('entered', 'exited', 'lease_acquires', 'lease_releases', 'lease_skips'))
    if c['entered'] < passes:
        raise Unmeasured(f"{c['entered']} passes ran, {passes} needed: nothing to balance")
    return c['entered'] == c['exited'] and c['lease_acquires'] == c['lease_releases'], c


def stack_used(memory, start, tid, base, size):
    """Bytes of a task's stack written since stock filled it with the id byte. `memory` was read at `start`."""
    at = base - start
    if at < 0 or at + size > len(memory):
        raise Unmeasured(f'task {tid}: stack {base:#x}+{size:#x} is outside the bytes read')
    seg = memory[at:at + size]
    if tid & 0xff == 0:
        raise Unmeasured('id 0 cannot be told from cleared memory')
    if not any(seg):
        raise Unmeasured(f'task {tid}: the stack reads all zero, so it was never filled or never read')
    fill = bytes([tid & 0xff])
    free = len(seg) - len(seg.lstrip(fill))
    if free == size:
        raise Unmeasured(f'task {tid}: nothing on the stack was ever written: the task did not start, or this snapshot is older')
    if seg[:16] != fill * 16:
        raise Unmeasured(f'task {tid}: the 16-byte guard is gone: an overflow or a wrong layout, not a high water')
    return size - free


def zero_fill_used(memory, base, top, start=None, gap=0x100):
    """High water of a stack in memory that starts zeroed: the deepest nonzero word above a `gap` of zeros."""
    start = base if start is None else start
    if start > base or start + len(memory) < top:
        raise Unmeasured('the stack is outside the bytes read')
    seg = memory[base - start:top - start]
    if not any(seg):
        raise Unmeasured('the stack reads all zero: never used or never read')
    zeros, deepest = 0, len(seg)
    for i in range(len(seg) - 4, -1, -4):
        if seg[i:i + 4] == bytes(4):
            zeros += 4
            if zeros >= gap:
                return len(seg) - deepest
        else:
            zeros, deepest = 0, i
    raise Unmeasured(f'no {gap}-byte zero run below the used part: the stack has no measurable bound')


def peek(report, address, size, key='peeks'):
    """The bytes a finished runner report holds for one address, whole."""
    if report.get('error'):
        raise Unmeasured(f"the run failed: {str(report['error'])[:80]}")
    rows = [r for r in report.get(key) or [] if int(str(r.get('address')), 0) == address]
    if not rows:
        raise Unmeasured(f'{address:#x} was not read')
    data = bytes.fromhex(rows[-1]['bytes'])
    if len(data) != size:
        raise Unmeasured(f'{address:#x}: {len(data)} bytes read, {size} expected')
    return data


def image(report, expected=None):
    """The loaded mod image's size from a run or a plan; `expected` refuses a snapshot of another build."""
    size = report.get('code_bytes')
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise Unmeasured(f'image size is {size!r}')
    if size > LIMIT:
        raise Unmeasured(f'image size {size} exceeds the {LIMIT}-byte region')
    if expected is not None and size != expected:
        raise Unmeasured(f'image is {size} bytes, {expected} expected: another build')
    return size, LIMIT - size


def audit():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from m87_tools import DEV, PROV
    runs, out = DEV / 'reports/custom-run', {}
    for path in sorted([*runs.glob('m85-stk-*/run.json'), *runs.glob('m87-stk-*/run.json'), *runs.glob('m87-pr-*/run.json')]):
        run = json.loads(path.read_text())
        try:
            ok, c = balance(run)
            out[path.parent.name] = dict(balanced=ok, **c)
        except Unmeasured as why:
            out[path.parent.name] = dict(unmeasured=str(why))
    (PROV / 'instruments').mkdir(parents=True, exist_ok=True)
    (PROV / 'instruments/audit.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for name, row in out.items():
        print(name, row)


if __name__ == '__main__':
    audit()
