# SPDX-License-Identifier: GPL-2.0-or-later
"""M67 Track A: decode a begin-log run (plan-beginlog). Prints, for each peek stage, the begin log rows
(kind, request+0xc0, request+0xa0, packet words 6|7), x100t_fx_raw words 22 (conversions marked) and 23
(passes | skipped << 16), the begin dump's request words 0x a0..0xac and packet words, and the saved JPEG sizes.
Usage: python reports/m67_tools/geometry.py RUN_DIR [RUN_DIR ...]"""
import json
import struct
import sys
from pathlib import Path

from PIL import Image


def words(hexs):
    b = bytes.fromhex(hexs)
    return struct.unpack('<%dI' % (len(b) // 4), b)


def decode(run):
    run = Path(run)
    r = json.loads((run / 'report.json').read_text())
    out = {'run': run.name, 'stages': [], 'jpegs': {}}
    stage = {}
    for p in r['peeks']:
        a, w = int(p['address'], 16), words(p['bytes'])
        if a == 0x5ddea0:
            stage = {'step': p['step']}
            out['stages'].append(stage)
            n = w[0]
            stage['begins'] = [(w[1 + 4 * i], w[2 + 4 * i], w[3 + 4 * i], w[4 + 4 * i] & 0xffff, w[4 + 4 * i] >> 16)
                               for i in range(min(n, 16))]
            stage['begin_count'] = n
        elif a == 0x5ddfa4:
            slots = []
            for s in range(2):
                req = w[1 + 128 * s: 1 + 128 * s + 64]
                st = w[1 + 128 * s + 64: 1 + 128 * s + 128]
                slots.append({'req_a0_ac': [hex(x) for x in req[0x28:0x2c]], 'req_c0': req[0x30],
                              'nonzero_state': sum(1 for x in st if x)})
            stage['dump_count'] = w[0]
            stage['dump'] = slots
        elif a == 0x5f17a0:
            stage['marked'] = w[22]
            stage['passes'] = w[23] & 0xffff
            stage['skipped'] = w[23] >> 16
    for j in sorted(run.rglob('*.JPG')):
        with Image.open(j) as im:
            out['jpegs'][j.name] = list(im.size)
    return out


if __name__ == '__main__':
    for d in sys.argv[1:]:
        print(json.dumps(decode(d)))
