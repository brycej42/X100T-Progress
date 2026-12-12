# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: decode how the X100T 1.11 still path chooses tone grid keys (X100T_M73_TONE_TABLE_VARIANTS.md). Read only.

    python reports/m73_tools/keymap.py DUMP.bin [BASE] > OUT.txt

Static facts (stock image, reports/m70_tools/armdis.py):
  0x947ad0(id) = byte[*(0xBE0748) + 0x9479b4(id)]; ids below 0x19000 map to themselves. The block behind 0xBE0748 is the
    camera's adjustment data (M62 `cfgdata_location`); DUMP.bin is that block as read at runtime (BASE = the pointer).
  0x109bf8c(code, variant, out): key = 0x947ad0(T[(code - 1) * 6 + variant]), T = u16[] at 0x1438200; code 0 gives key 0
    only if 0x9e0634(.., 0x50) is false (see the listing).
  0x109c0fc: code = 0x947ad0(u16 0x14385cc[(m - 1) * 25 + HL * 5 + SH]); m from 0x1437e08 / 0x1437bd4 / 0x1437a10.
  0x109bfe0: codes from u16 0x1437e6c / 0x1437a24 [43 * a + b - 1]; blends the two keys by state byte +0x19c."""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402

IMG = stock_image.load('x100t-111')


def u16(a, n):
    return list(struct.unpack('<%dH' % n, IMG.read(a, 2 * n)))


def main(dump, base=0x42068000):
    d = Path(dump).read_bytes()
    cfg = lambda i: d[i] if i < len(d) else None  # noqa: E731
    key = lambda code, var: cfg(u16(0x1438200 + 2 * ((code - 1) * 6 + var), 1)[0]) if code else 0  # noqa: E731
    print('pointer base 0x%x, block %d bytes' % (base, len(d)))
    for name, a, n in (('0x1437e08', 0x1437e08, 20), ('0x1437bd4', 0x1437bd4, 20), ('0x1437a10', 0x1437a10, 10)):
        print('mode table', name, [cfg(i) for i in u16(a, n)])
    codes = [cfg(i) for i in u16(0x14385cc, 75)]
    for b in range(3):
        print('0x14385cc block m=%d (HL idx * 5 + SH idx):' % (b + 1), codes[25 * b:25 * b + 25])
        print('   keys variant 0..5:', [[key(c, v) for v in range(6)] for c in codes[25 * b:25 * b + 25]])
    for name, a in (('0x1437e6c', 0x1437e6c), ('0x1437a24', 0x1437a24)):
        cs = [cfg(i) for i in u16(a, 43 * 2)]
        print('blend table', name, 'codes', cs)
        print('   keys variant 0:', [key(c, 0) for c in cs])
    print('code -> key per variant 0..5, codes 1..80:')
    for c in range(1, 81):
        ks = [key(c, v) for v in range(6)]
        print('  code %d' % c, ks)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x42068000)
