# SPDX-License-Identifier: GPL-2.0-or-later
"""M62: static callers of the X100T 1.11 stock keyboard routines (M61 map), and literal references to their addresses
(function-pointer tables), over every loaded resident unit. ARM BL/BLX/B immediates and aligned literal words only.
Read-only. Usage: python reports/m62_tools/keyboard_callers.py OUT.json"""
import json
import struct
import sys

sys.path.insert(0, 'src')
from x100t_dev import stock_image  # noqa: E402

TARGETS = {0x107c714: 'init', 0x107b2c4: 'dispatch', 0x107a834: 'insert', 0x107a538: 'delete', 0x107a00c: 'cursor',
           0x1079e20: 'trim', 0x107a714: 'page_lookup_a', 0x107a7a4: 'page_lookup_b', 0xfe80e8: 'wireless_general',
           0xfe81d8: 'wireless_keys', 0x107c7c8: 'after_init', 0x107b9c8: 'routine_107b9c8', 0x107c010: 'routine_107c010'}


def main():
    image = stock_image.load('x100t-111')
    calls = {name: [] for name in TARGETS.values()}
    literals = {name: [] for name in TARGETS.values()}
    for region in image.regions:
        data = region.data
        for off in range(0, len(data) - 3, 4):
            word = struct.unpack_from('<I', data, off)[0]
            pc = region.address + off
            if word in TARGETS or (word & ~1) in TARGETS:
                literals[TARGETS[word & ~1]].append(hex(pc))
            if (word >> 25) & 7 == 5 and (word >> 28) != 0xf:      # B/BL
                imm = word & 0xffffff
                if imm & 0x800000:
                    imm -= 1 << 24
                target = (pc + 8 + (imm << 2)) & 0xffffffff
                if target in TARGETS:
                    kind = 'bl' if word & (1 << 24) else 'b'
                    calls[TARGETS[target]].append([hex(pc), kind, region.role])
    out = dict(firmware='x100t-111', targets={hex(k): v for k, v in TARGETS.items()}, calls=calls, literals=literals)
    open(sys.argv[1], 'w').write(json.dumps(out, indent=1))
    for name in TARGETS.values():
        print(name, 'calls', calls[name][:12], 'literals', literals[name][:8])


if __name__ == '__main__':
    main()
