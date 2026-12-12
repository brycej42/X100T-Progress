# SPDX-License-Identifier: GPL-2.0-or-later
"""M63: static search for film conversion-row tables (14 rows of 4 words whose first words are 0..13, the layout
film_menu.conversion() verifies) and for the words that point at them, over every resident unit of X100T 1.11.
Read-only. Usage: python reports/m63_tools/conversion_slots.py OUT.json"""
import json
import struct
import sys

sys.path.insert(0, 'src')
from x100t_dev import stock_image  # noqa: E402

ROWS = 14


def main():
    image = stock_image.load('x100t-111')
    words = {}
    for region in image.regions:
        for off in range(0, len(region.data) - 3, 4):
            words[region.address + off] = struct.unpack_from('<I', region.data, off)[0]
    tables = []
    for at, w in words.items():
        if w == 0 and all(words.get(at + 16 * i) == i for i in range(ROWS)):
            tables.append(at)
    pointers = {hex(t): sorted(hex(a) for a, w in words.items() if w == t) for t in tables}
    rows = {hex(t): [[words.get(t + 16 * i + 4 * k) for k in range(4)] for i in range(ROWS)] for t in tables}
    out = dict(firmware='x100t-111', tables=[hex(t) for t in tables], pointers=pointers, rows=rows)
    open(sys.argv[1], 'w').write(json.dumps(out, indent=1))
    for t in tables:
        print(hex(t), 'pointed from', pointers[hex(t)][:8], 'col1', [r[1] for r in rows[hex(t)]][:14])


if __name__ == '__main__':
    main()
