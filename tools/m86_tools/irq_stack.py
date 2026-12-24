# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 §11 (X100T_M86_TASK_STACK.md): the interrupt stack's high water, read passively.

kernel0's IRQ entry (0x40204) moves to a dedicated interrupt stack whose top is 0xFFFFA000 (literal at 0x40370) at the
first nesting level. Runs m86-irq-A (stock, stage A) and m86-irq-G (default plan) read 0xFFFF0000..0xFFFFA000 with PEEK
after boot and again after a RAW CONVERSION and a following shot. The deepest written word is the high water; the zero
run below it and the next nonzero word bound the free space seen.
    python reports/m86_tools/irq_stack.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import m86_tools  # noqa: E402,F401  (installs the write guard)
from m86_tools import instruments  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
Q = DEV.parents[2] / 'm59-experimental/m60/qual80'
OUT = DEV / 'reports/m86-prov/irq/summary.json'
BASE, TOP = 0xFFFF0000, 0xA000


def measure(b):
    used = instruments.zero_fill_used(b, 0, TOP)         # refuses an unread (all zero) or unbounded window
    i, zeros, deepest = TOP - 4, 0, TOP
    while i >= 0:
        if b[i:i + 4] == bytes(4):
            zeros += 4
            if zeros >= 0x100:
                break
        else:
            zeros, deepest = 0, i
        i -= 4
    assert TOP - deepest == used
    below = max((j for j in range(0, deepest, 4) if b[j:j + 4] != bytes(4)), default=None)
    return {'deepest': hex(BASE + deepest), 'high_water': TOP - deepest,
            'next_nonzero_below': hex(BASE + below) if below is not None else None,
            'zero_bytes_below': deepest - below - 4 if below is not None else deepest}


def main():
    result = {}
    for name in ('m86-irq-A', 'm86-irq-G'):
        r = json.loads((Q / name / 'report.json').read_text())
        peeks = [x for x in r['peeks'] if x['address'] == hex(BASE)]
        result[name] = {'error': r.get('error'), 'peeks': [dict(step=x['step'], **measure(bytes.fromhex(x['bytes']))) for x in peeks]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
