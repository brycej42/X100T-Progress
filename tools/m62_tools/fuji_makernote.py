# SPDX-License-Identifier: GPL-2.0-or-later
"""M62: read selected Fujifilm maker-note tags (film mode 0x1401, white balance 0x1002, WB fine tune 0x100a, color 0x1003,
sharpness 0x1001, tones 0x1040/0x1041) and image size from JPEG files; prints JSON per file. Host-side, read only.
Usage: python reports/m62_tools/fuji_makernote.py FILE..."""
import json
import struct
import sys

TAGS = {0x1401: 'film_mode', 0x1002: 'white_balance', 0x100a: 'wb_fine_tune', 0x1003: 'color', 0x1001: 'sharpness',
        0x1040: 'shadow_tone', 0x1041: 'highlight_tone', 0x1400: 'dynamic_range', 0x1403: 'dynamic_range_setting'}


def ifd(data, base, offset, endian, cb):
    count = struct.unpack_from(endian + 'H', data, base + offset)[0]
    for i in range(count):
        tag, kind, n, value = struct.unpack_from(endian + 'HHII', data, base + offset + 2 + 12 * i)
        raw = data[base + offset + 2 + 12 * i + 8: base + offset + 2 + 12 * i + 12]
        cb(tag, kind, n, value, raw)
    return struct.unpack_from(endian + 'I', data, base + offset + 2 + 12 * count)[0]


def read(path):
    data = open(path, 'rb').read()
    at = data.find(b'Exif\0\0')
    tiff = at + 6
    endian = '<' if data[tiff:tiff + 2] == b'II' else '>'
    out = {'bytes': len(data)}
    exif = []

    def top(tag, kind, n, value, raw):
        if tag == 0x8769:
            exif.append(value)
    ifd(data, tiff, struct.unpack_from(endian + 'I', data, tiff + 4)[0], endian, top)
    maker = []

    def sub(tag, kind, n, value, raw):
        if tag == 0x927c:
            maker.append(value)
        if tag in (0xa002, 0xa003):
            out['width' if tag == 0xa002 else 'height'] = value if kind == 4 else struct.unpack_from(endian + 'H', raw)[0]
    ifd(data, tiff, exif[0], endian, sub)
    mn = tiff + maker[0]
    assert data[mn:mn + 8] == b'FUJIFILM'

    def fuji(tag, kind, n, value, raw):
        if tag in TAGS:
            if kind == 3 and n == 1:
                out[TAGS[tag]] = hex(struct.unpack_from('<H', raw)[0])
            elif kind == 9 and n == 2:
                out[TAGS[tag]] = list(struct.unpack_from('<ii', data, mn + value))
            elif kind == 8 and n == 1:
                out[TAGS[tag]] = struct.unpack_from('<h', raw)[0]
            else:
                out[TAGS[tag]] = f'kind {kind} count {n} value {value}'
    ifd(data, mn, struct.unpack_from('<I', data, mn + 8)[0], '<', fuji)
    return out


if __name__ == '__main__':
    for path in sys.argv[1:]:
        print(json.dumps(dict(file=path, **read(path))))
