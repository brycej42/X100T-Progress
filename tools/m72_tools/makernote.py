# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: the settings a JPEG records (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md). Read only.

    python reports/m72_tools/makernote.py JPEG [JPEG ...]

EXIF exposure, ISO, aperture and white balance, and the FUJIFILM maker-note tags the stock writer fills: 0x1001
sharpness, 0x1002 white balance, 0x1003 saturation (color), 0x1040 shadow tone, 0x1041 highlight tone, 0x100e noise
reduction, 0x1400 dynamic range, 0x1401 film mode, 0x1402 dynamic range setting. Only tags present are printed; nothing
is inferred."""
import struct
import sys

from PIL import Image

TAGS = {0x1001: 'sharpness', 0x1002: 'white_balance', 0x1003: 'color', 0x100e: 'noise_reduction', 0x1040: 'shadow_tone',
        0x1041: 'highlight_tone', 0x1400: 'dynamic_range', 0x1401: 'film_mode', 0x1402: 'dynamic_range_setting'}


def maker(note):
    if not note.startswith(b'FUJIFILM'):
        return {}
    off = struct.unpack_from('<I', note, 8)[0]
    n = struct.unpack_from('<H', note, off)[0]
    out = {}
    for i in range(n):
        tag, typ, count, value = struct.unpack_from('<HHII', note, off + 2 + 12 * i)
        if tag in TAGS:
            if typ == 3:                                                  # SHORT
                out[TAGS[tag]] = value & 0xffff
            elif typ == 8:                                                # SSHORT
                out[TAGS[tag]] = struct.unpack('<h', struct.pack('<H', value & 0xffff))[0]
            elif typ == 9:                                                # SLONG: tones, -16 per +1 level
                out[TAGS[tag]] = struct.unpack('<i', struct.pack('<I', value))[0]
            else:
                out[TAGS[tag]] = value
    return out


def read(path):
    sub = Image.open(path).getexif().get_ifd(0x8769)
    return dict(exposure_time=float(sub.get(0x829a, 0)), f_number=float(sub.get(0x829d, 0)), iso=sub.get(0x8827),
                exif_white_balance=sub.get(0xa403), **maker(bytes(sub.get(0x927c, b''))))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, read(p))
