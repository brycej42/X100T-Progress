# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock tab-icon vectors, read from X100T 1.11's catalog (0x2c0910, 12-byte records), read only."""
import bisect, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
import gvff
sys.path.insert(0, str(Path(__file__).resolve().parent))
from x100t_dev import menu_abi, stock_image

STOCK_CATALOG = 0x2c0910
LAST = 0xbf0
img = menu_abi.Image(stock_image.load(menu_abi.FIRMWARE).regions)
records = [(img.word(STOCK_CATALOG + 12 * k) & 0xffff, img.word(STOCK_CATALOG + 12 * k) >> 16,
            img.word(STOCK_CATALOG + 12 * k + 4), img.word(STOCK_CATALOG + 12 * k + 8)) for k in range(LAST + 1)]
bounds = sorted({r[3] for r in records})


def blob(key):
    width, height, kind, at = records[key & 0xffffff]
    end = bounds[bisect.bisect_right(bounds, at)]
    data = b''.join(img.word(a).to_bytes(4, 'little') for a in range(at, end, 4))
    return (width, height, kind), data


if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for key in map(lambda s: int(s, 16), sys.argv[2:]):
        meta, data = blob(key)
        g = gvff.GVFF.parse(data)
        print(hex(key), meta, len(data), 'paths', len(g.paths), [len(p.segments) for p in g.paths])
        __import__("vector_preview").render(g).save(out / f'{key:x}.png')
