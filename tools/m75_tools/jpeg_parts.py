# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: list a JPEG's segments and every embedded JPEG (SOI..EOI inside APPn, e.g. the Exif thumbnail and an MPF or
maker preview) with its frame size, and write the embedded images beside an output prefix. Read only on the input.
    python reports/m75_tools/jpeg_parts.py FILE.JPG [OUT_PREFIX]"""
import struct
import sys
from pathlib import Path


def frame(b):
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            return None
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            return struct.unpack('>HH', b[i + 5:i + 9])[::-1]
        if m == 0xD8 or 0xD0 <= m <= 0xD7 or m == 0x01:
            i += 2
            continue
        i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return None


def segments(b):
    i, out = 2, []
    while i + 4 <= len(b) and b[i] == 0xFF:
        m = b[i + 1]
        n = struct.unpack('>H', b[i + 2:i + 4])[0]
        out.append((i, m, n))
        if m == 0xDA:
            break
        i += 2 + n
    return out


def embedded(b):
    out, i = [], 2
    while True:
        i = b.find(b'\xff\xd8\xff', i)
        if i < 0:
            return out
        j = b.find(b'\xff\xd9', i)
        sub = b[i:j + 2]
        out.append((i, len(sub), frame(sub)))
        i += 3


def main():
    path = Path(sys.argv[1])
    b = path.read_bytes()
    print('main frame', frame(b), 'bytes', len(b))
    for at, m, n in segments(b):
        print('  segment %#x at %d length %d %s' % (0xFF00 | m, at, n, b[at + 4:at + 10]))
    for k, (at, n, f) in enumerate(embedded(b)):
        print('  embedded at %d bytes %d frame %s' % (at, n, f))
        if len(sys.argv) > 2:
            Path(f'{sys.argv[2]}-{k}.jpg').write_bytes(b[at:at + n])


if __name__ == '__main__':
    main()
