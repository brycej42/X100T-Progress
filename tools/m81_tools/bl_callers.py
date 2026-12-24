# SPDX-License-Identifier: GPL-2.0-or-later
"""M81: every ARM BL/BLX(imm) in the X100T 1.11 stock image that targets the given addresses, read only.
    python reports/m81_tools/bl_callers.py TARGET [TARGET ...]"""
import struct
import sys
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from x100t_dev import stock_image  # noqa: E402

img = stock_image.load('x100t-111')
targets = {int(v, 16) for v in sys.argv[1:]}
for r in img.regions:
    d = r.data
    for o in range(0, len(d) - 3, 4):
        w = struct.unpack_from('<I', d, o)[0]
        if (w & 0x0f000000) == 0x0b000000 and (w >> 28) != 0xf:
            off = (w & 0xffffff) << 2
            if off & 0x2000000:
                off -= 0x4000000
            t = r.address + o + 8 + off
            if t in targets:
                print('%#x -> %#x  word %08x' % (r.address + o, t, w))
