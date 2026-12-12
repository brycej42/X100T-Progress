# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: which stock paths look up which tone grid keys at a shot (X100T_M73_TONE_TABLE_VARIANTS.md). Read only.

    python reports/m73_tools/key_consumers.py RUN_DIR DUMP.bin > OUT.txt

RUN_DIR holds a memory watch (watch00.json) over the code tables 0x1437a00-0x1438700 and the grid 0xb6289c-0xb654e8, and a
bus watch (bus00.json) of the still engine. DUMP.bin is the adjustment block (keymap.py). Reads are grouped into
lookups: a read of the mode table (0x1437e08 / 0x1437bd4 / 0x1437a10, pc in 0x109c0fc) or of the blend tables
(0x1437e6c / 0x1437a24, pc in 0x109bfe0) starts a path; reads of 0x14385cc give its block and HL / SH index; reads of
0x1438200 give code and variant; the grid entry read by 0x93b4cc gives the key. Each lookup is then placed against the
still-engine writes that follow it."""
import json
import struct
import sys
from collections import Counter
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402

GRID, ENTRY = 0xb6289c, 0x30


def main(run, dump):
    img = stock_image.load('x100t-111')
    cfg = Path(dump).read_bytes()
    w = json.load(open(Path(run) / 'watch00.json'))
    recs = [r for r in w['records'] if r.get('pc') is not None]
    keys_by_entry = {i: img.u32(GRID + ENTRY * i) for i in range(img.u32(0xb654e4))}
    ev = []
    for r in recs:
        a, pc = r['address'], r['pc']
        if 0x1437e08 <= a < 0x1437e6c:
            i = (a - 0x1437e08) // 2
            ev.append((r['instructions'], 'mode', pc, 'row %d film %d -> m %d' % (i // 10, i % 10, cfg[struct.unpack('<H', img.read(a & ~1, 2))[0]])))
        elif 0x1437bd4 <= a < 0x1437bfc or 0x1437a10 <= a < 0x1437a24:
            ev.append((r['instructions'], 'mode-special', pc, hex(a)))
        elif 0x1437e6c <= a < 0x1437f18 or 0x1437a24 <= a < 0x1437ad0:
            ev.append((r['instructions'], 'blendtab', pc, hex(a)))
        elif 0x14385cc <= a < 0x14386f0:
            i = (a - 0x14385cc) // 2
            ev.append((r['instructions'], 'hlsh', pc, 'm %d HLin %d SHin %d' % (i // 25 + 1, i % 25 // 5, i % 5)))
        elif 0x1438200 <= a < 0x14385cc:
            i = (a - 0x1438200) // 2
            ev.append((r['instructions'], 'code', pc, 'code %d variant %d' % (i // 6 + 1, i % 6)))
        elif GRID <= a < GRID + ENTRY * 236 and (a - GRID) % ENTRY == 0:
            ev.append((r['instructions'], 'key', pc, keys_by_entry[(a - GRID) // ENTRY]))
    ev.sort(key=lambda e: e[0])
    # one lookup = the events up to and including the matched grid key read at its final position
    out, cur = [], []
    last_key = None
    for e in ev:
        if e[1] == 'key':
            last_key = e
            continue
        if last_key is not None and cur:
            out.append((cur, last_key)); cur = []
        last_key = None
        cur.append(e)
    if cur:
        out.append((cur, last_key))
    bus = json.load(open(Path(run) / 'bus00.json'))
    tx = bus['transactions'] if isinstance(bus, dict) else bus
    gains = sorted(t['instructions'] if 'instructions' in t else t['tick'] for t in tx
                   if 0xfff44108 <= int(str(t['address']), 0) < 0xfff44134 and t['operation'] == 'write')
    print('lookups', len(out), '; still-engine gain-table writes', len(gains))
    summary = Counter()
    for cur, k in out:
        desc = ' | '.join('%s@%x %s' % (e[1], e[2], e[3]) for e in cur)
        key = k[3] if k else None
        summary[(cur[0][1], cur[0][3] if cur[0][1] == 'mode' else '', key)] += 1
        print('instr %s key %s : %s' % (cur[0][0], key, desc))
    print('\nsummary (path, mode row, key): count')
    for k, v in sorted(summary.items(), key=str):
        print(' ', k, v)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
