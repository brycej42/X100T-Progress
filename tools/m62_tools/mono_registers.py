# SPDX-License-Identifier: GPL-2.0-or-later
"""M62: static references to the reported monochrome-color registers (0xFFF4454C, 0xFFF44560, 0xFFF44564-0xFFF44574)
and to nearby words of the same block, as aligned literal words over every loaded resident unit of X100T 1.11.
Read-only; no emulation. Usage: python reports/m62_tools/mono_registers.py OUT.json"""
import json
import struct
import sys

sys.path.insert(0, 'src')
from x100t_dev import stock_image  # noqa: E402

NAMED = [0xFFF4454C, 0xFFF44560] + list(range(0xFFF44564, 0xFFF44578, 4))
LOW, HIGH = 0xFFF44400, 0xFFF44700


def main():
    image = stock_image.load('x100t-111')
    hits = {}
    for region in image.regions:
        data = region.data
        for off in range(0, len(data) - 3, 4):
            word = struct.unpack_from('<I', data, off)[0]
            if LOW <= word < HIGH:
                hits.setdefault(hex(word), []).append([hex(region.address + off), region.role])
    named = {hex(a): hits.get(hex(a), []) for a in NAMED}
    out = dict(firmware='x100t-111', block=[hex(LOW), hex(HIGH)], named=named, block_literals=hits)
    open(sys.argv[1], 'w').write(json.dumps(out, indent=1))
    for k, v in named.items():
        print(k, len(v), v[:6])
    print('block literal words:', len(hits), sorted(hits)[:40])


if __name__ == '__main__':
    main()
