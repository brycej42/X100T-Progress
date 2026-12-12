# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: the first difference between two runs' ordered bus transaction streams (multi-frame capture, a private upstream change).
Read only.

    python reports/m72_tools/first_divergence.py RUN_A RUN_B [OUT.json]

Each stream is bus00.json's accepted transactions in order (experimental/m63_loader/run.py BW/BWE, M71), compared as
(operation, address, value, pc). Ticks are not compared: they shift with every earlier difference. Prints the common
prefix length, the first differing transaction of each run with 8 transactions of context, and each stream's
transaction count by 0x100-byte block after the divergence."""
import json
import sys
from collections import Counter
from pathlib import Path


def stream(run):
    data = json.loads((Path(run) / 'bus00.json').read_text())
    return [t for t in data['transactions'] if t['accepted']], data.get('omitted', 0)


def view(t):
    return dict(op=t['operation'], address=hex(t['address']), value=hex(t['value']), pc=hex(t['pc']), tick=t['tick'])


def compare(a, b):
    sa, oa = stream(a)
    sb, ob = stream(b)
    key = lambda t: (t['operation'], t['address'], t['value'], t['pc'])  # noqa: E731
    n = 0
    while n < min(len(sa), len(sb)) and key(sa[n]) == key(sb[n]):
        n += 1
    blocks = lambda s: {hex(k): v for k, v in sorted(Counter(t['address'] & ~0xFF for t in s[n:]).items())}  # noqa: E731
    return dict(a=str(a), b=str(b), a_transactions=len(sa), b_transactions=len(sb), a_omitted=oa, b_omitted=ob,
                common_prefix=n, identical=n == len(sa) == len(sb),
                a_first=[view(t) for t in sa[max(0, n - 8):n + 8]], b_first=[view(t) for t in sb[max(0, n - 8):n + 8]],
                a_after_blocks=blocks(sa), b_after_blocks=blocks(sb))


if __name__ == '__main__':
    r = compare(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps(r, indent=1))
    print(f"{r['a_transactions']} / {r['b_transactions']} transactions; common prefix {r['common_prefix']}; identical {r['identical']}")
    k = min(8, r['common_prefix'])
    print('A:', r['a_first'][k:k + 3])
    print('B:', r['b_first'][k:k + 3])
