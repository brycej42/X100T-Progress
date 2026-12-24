# SPDX-License-Identifier: GPL-2.0-or-later
"""M81: find a byte pattern in the X100T 1.11 stock image and code references (literal words, MOVW/MOVT pairs) to
each hit, read only. python reports/m81_tools/find_bytes.py HEX"""
import struct
import sys
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from x100t_dev import stock_image  # noqa: E402
from m80_tools.size_table import references  # noqa: E402

img = stock_image.load('x100t-111')
pat = bytes.fromhex(sys.argv[1])
for r in img.regions:
    i = r.data.find(pat)
    while i >= 0:
        a = r.address + i
        lit, pairs = references(img, a, a + len(pat))
        print(hex(a), 'literals', [hex(x) for x in lit][:8], 'movw/movt', [tuple(map(hex, p)) if isinstance(p, tuple) else hex(p) for p in pairs][:8])
        i = r.data.find(pat, i + 1)
