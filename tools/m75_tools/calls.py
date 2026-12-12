# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: list direct BL/B calls into given targets from the verified X100T 1.11 image (static, read only).
    python reports/m75_tools/calls.py TARGET[,TARGET...] [LO HI]
Without LO HI every loaded region is scanned. Each hit prints the site, its word and the target."""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402


def branch_target(site, word):
    if (word >> 28) == 0xF or ((word >> 25) & 7) != 5:
        return None
    off = word & 0xFFFFFF
    if off & 0x800000:
        off -= 1 << 24
    return site + 8 + 4 * off, 'BL' if word & (1 << 24) else 'B'


def main():
    targets = {int(t, 0) for t in sys.argv[1].split(',')}
    lo, hi = (int(sys.argv[2], 0), int(sys.argv[3], 0)) if len(sys.argv) > 3 else (0, 1 << 32)
    img = stock_image.load('x100t-111')
    for r in img.regions:
        n = len(r.data) // 4
        words = struct.unpack('<%dI' % n, r.data[:n * 4])
        for i, w in enumerate(words):
            site = r.address + 4 * i
            if not lo <= site < hi:
                continue
            bt = branch_target(site, w)
            if bt and bt[0] in targets:
                print(hex(site), '%08x' % w, bt[1], hex(bt[0]))


if __name__ == '__main__':
    main()
