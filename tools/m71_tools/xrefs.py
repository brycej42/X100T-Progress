# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: ARM BL/B and literal-pool cross-references into a target, over the verified X100T 1.11 stock image (read only).

    python reports/m71_tools/xrefs.py TARGET [TARGET ...]

Scans every 4-byte-aligned word of the stock image's code regions (x100t_dev.stock_image) as an ARM instruction: a
BL/B whose target equals TARGET, and a literal word equal to TARGET (or TARGET|1). Thumb code is not decoded; ARM is
the X100T's main-firmware instruction set for these routines. Prints each site with its kind."""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402


def xrefs(targets):
    img = stock_image.load('x100t-111')
    targets = set(targets)
    out = []
    for r in img.regions:
        data = r.data
        n = len(data) // 4
        words = struct.unpack('<%dI' % n, data[:n * 4])
        for i, w in enumerate(words):
            at = r.address + 4 * i
            if (w >> 25) & 7 == 5 and (w >> 28) != 0xF:            # B / BL, any condition
                off = w & 0xFFFFFF
                if off & 0x800000:
                    off -= 1 << 24
                dest = (at + 8 + 4 * off) & 0xFFFFFFFF
                if dest in targets:
                    out.append((at, 'bl' if w & (1 << 24) else 'b', dest, w))
            if w in targets or (w & ~1) in targets:
                out.append((at, 'literal', w & ~1, w))
    return out


if __name__ == '__main__':
    for at, kind, dest, w in xrefs([int(t, 0) for t in sys.argv[1:]]):
        print(f'{at:#09x} {kind:8s} -> {dest:#x} ({w:08x})')
