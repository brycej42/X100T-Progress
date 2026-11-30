# SPDX-License-Identifier: GPL-2.0-or-later
"""FujiMod recipe-exif, host-only SD-side transformation (M30): write the recipe in effect into the JPEG's EXIF
ImageDescription (IFD0 tag 0x010E).

The camera's JPEG is not touched in place by any firmware change: this rewrites a copy on the host. The X100T's Exif
APP1 is close to the 64 KiB segment limit (its IFD1 thumbnail), so the tag is inserted into IFD0 in place and every
absolute TIFF offset after the insertion point is re-based (IFD0 values, Exif/GPS/Interop pointers, the IFD1 pointer and
its thumbnail offset; the Fuji MakerNote uses offsets relative to itself). If the result would exceed the segment
limit, or the file is not a JPEG with an Exif APP1, the call refuses instead of writing anything. A stock shot (no
recipe) is returned unchanged. Bytes after the APP1 segment are never modified."""
import struct

from .recipe_editor import Recipe, card_film_id

IMAGE_DESCRIPTION = 0x010E
POINTER_TAGS = {0x8769, 0x8825, 0xA005}          # Exif IFD, GPS IFD, Interop IFD
THUMBNAIL_OFFSET = 0x0201
TYPE_SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8}
SEGMENT_LIMIT = 0xFFFF


class ExifError(ValueError):
    pass


FILM_CODES = {
    'Provia': 'STD', 'Velvia': 'V', 'Astia': 'S', 'Classic Chrome': 'CC', 'Pro Neg. Hi': 'NH', 'Pro Neg. Std': 'NS',
    'Monochrome STD': 'B', 'Monochrome': 'B', 'Monochrome Yellow': 'BYe', 'Monochrome Red': 'BR', 'Monochrome Green': 'BG',
    'Sepia': 'SEP', 'Eterna': 'E', 'Classic Negative': 'NC', 'Eterna Bleach Bypass': 'EB', 'Nostalgic Negative': 'NN',
    'Reala Ace': 'RA', 'Acros': 'A', 'Acros Yellow': 'AYe', 'Acros Red': 'AR', 'Acros Green': 'AG'}


def summary(recipe, limit=None):
    """Compact, deterministic ASCII text of the recipe in effect. With `limit` (characters), only the recipe name is
    shortened to fit; if the fixed fields alone exceed it, ExifError."""
    r = recipe
    wb = 'AWB' if r.white_balance == 'Auto' else ('%dK' % r.wb_kelvin if r.white_balance == 'Kelvin' and r.wb_kelvin
                                                  else r.white_balance.replace(' ', ''))
    card = card_film_id(r.film_simulation)               # M34: a card film is coded by its ID, e.g. C202
    film = FILM_CODES[r.film_simulation] if card is None else 'C%d' % card
    rest = ' %s %s %s%+d%+d H%+dS%+dC%+dSh%+dN%+d%s' % (
        film, r.dynamic_range, wb, r.white_balance_red, r.white_balance_blue,
        r.highlight, r.shadow, r.color, r.sharpness, r.high_iso_nr, ' ISO%d' % r.iso if r.iso else '')
    name = ''.join(c for c in r.name if 32 <= ord(c) < 127)
    if limit is not None:
        room = limit - len('FM:') - len(rest)
        if room < 1:
            raise ExifError('recipe summary does not fit the Exif segment')
        name = name[:room]
    return 'FM:' + name + rest


def room_for_text(data):
    """Characters available for an inserted ImageDescription before the Exif segment limit."""
    at, length = _app1(data)
    return SEGMENT_LIMIT - length - 12 - 1        # one IFD entry and the NUL


def _app1(data):
    if data[:2] != b'\xff\xd8':
        raise ExifError('not a JPEG')
    i = 2
    while i + 4 <= len(data) and data[i] == 0xFF:
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker == 0xE1 and data[i + 4:i + 10] == b'Exif\x00\x00':
            return i, length
        if marker == 0xDA:
            break
        i += 2 + length
    raise ExifError('no Exif APP1 segment')


def _ifd_entries(t, e, off):
    n = struct.unpack(e + 'H', t[off:off + 2])[0]
    return n, [struct.unpack(e + 'HHI4s', t[off + 2 + 12 * k: off + 14 + 12 * k]) for k in range(n)]


def insert_description(data, text):
    """Return a copy of JPEG `data` whose IFD0 ImageDescription is `text`. Refuses an existing ImageDescription."""
    try:
        raw = text.encode('ascii') + b'\x00'
    except UnicodeEncodeError:
        raise ExifError('ImageDescription must be ASCII')
    at, length = _app1(data)
    t = bytearray(data[at + 10:at + 2 + length])
    e = '<' if t[:2] == b'II' else '>' if t[:2] == b'MM' else None
    if e is None:
        raise ExifError('bad TIFF header')
    ifd0 = struct.unpack(e + 'I', t[4:8])[0]
    n, entries = _ifd_entries(t, e, ifd0)
    if any(tag == IMAGE_DESCRIPTION for tag, *_ in entries):
        raise ExifError('ImageDescription already present')
    insert_at = ifd0 + 2 + 12 * n                    # every offset >= this moves by 12

    def shift(v):
        return v + 12 if v >= insert_at else v

    def rebase_ifd(off, ifd_index):
        """Re-base value offsets and pointers of the IFD at `off` (pre-insert coordinates); returns the pointer list."""
        cnt, ents = _ifd_entries(t, e, off)
        follow = []
        for k, (tag, typ, count, value) in enumerate(ents):
            size = TYPE_SIZES.get(typ, 1) * count
            pos = off + 2 + 12 * k + 8
            v = struct.unpack(e + 'I', value)[0]
            if tag in POINTER_TAGS:
                follow.append(v)
                struct.pack_into(e + 'I', t, pos, shift(v))
            elif tag == THUMBNAIL_OFFSET and ifd_index == 1:
                struct.pack_into(e + 'I', t, pos, shift(v))
            elif size > 4:
                struct.pack_into(e + 'I', t, pos, shift(v))
        nxt_pos = off + 2 + 12 * cnt
        nxt = struct.unpack(e + 'I', t[nxt_pos:nxt_pos + 4])[0]
        if nxt:
            struct.pack_into(e + 'I', t, nxt_pos, shift(nxt))
        return follow, nxt

    seen = set()
    queue = [(ifd0, 0)]
    while queue:
        off, index = queue.pop()
        if off in seen or not 8 <= off < len(t):
            continue
        seen.add(off)
        follow, nxt = rebase_ifd(off, index)
        queue += [(p, 2) for p in follow]
        if index == 0 and nxt:
            queue.append((nxt, 1))
    end = len(t) + 12
    entry = struct.pack(e + 'HHII', IMAGE_DESCRIPTION, 2, len(raw), end) if len(raw) > 4 else \
        struct.pack(e + 'HHI', IMAGE_DESCRIPTION, 2, len(raw)) + raw.ljust(4, b'\x00')
    ents = [struct.pack(e + 'HHI4s', *x) for x in _ifd_entries(t, e, ifd0)[1]]
    tags = [x[0] for x in _ifd_entries(t, e, ifd0)[1]]
    k = sum(1 for tag in tags if tag < IMAGE_DESCRIPTION)
    new_ifd = struct.pack(e + 'H', n + 1) + b''.join(ents[:k]) + entry + b''.join(ents[k:])
    body = bytes(t[:ifd0]) + new_ifd + bytes(t[ifd0 + 2 + 12 * n:]) + (raw if len(raw) > 4 else b'')
    seg_len = 2 + 6 + len(body)
    if seg_len > SEGMENT_LIMIT:
        raise ExifError('Exif segment would exceed 64 KiB (%d bytes)' % seg_len)
    return data[:at] + b'\xff\xe1' + struct.pack('>H', seg_len) + b'Exif\x00\x00' + body + data[at + 2 + length:]


def tag_shot(data, recipe):
    """The SD-side transform: a recipe shot gains its ImageDescription; a stock shot (recipe None) is unchanged."""
    if recipe is None:
        return data
    if not isinstance(recipe, Recipe):
        raise ExifError('recipe must be a recipe_editor.Recipe')
    recipe.validate()
    existing = description(data)
    if existing is not None:
        # Idempotent: the text this recipe produces at that length is a no-op; any other text is refused, never re-tagged.
        try:
            same = existing == summary(recipe, limit=len(existing))
        except ExifError:
            same = False
        if same:
            return data
        raise ExifError('ImageDescription already present')
    return insert_description(data, summary(recipe, limit=room_for_text(data)))


def description(data):
    """The IFD0 ImageDescription text, or None."""
    at, length = _app1(data)
    t = data[at + 10:at + 2 + length]
    e = '<' if t[:2] == b'II' else '>'
    ifd0 = struct.unpack(e + 'I', t[4:8])[0]
    for tag, typ, count, value in _ifd_entries(t, e, ifd0)[1]:
        if tag == IMAGE_DESCRIPTION:
            raw = value[:count] if count <= 4 else t[struct.unpack(e + 'I', value)[0]:][:count]
            return raw.split(bytes(1))[0].decode('ascii', 'replace')
    return None


def has_description(data):
    return description(data) is not None


def write_tagged(path_in, path_out, recipe):
    """Write the tagged copy; refuses to overwrite the input or an existing file."""
    from pathlib import Path
    path_in, path_out = Path(path_in), Path(path_out)
    if path_out.resolve() == path_in.resolve():
        raise ExifError('refusing to rewrite the camera file in place')
    if path_out.exists():
        raise ExifError('refusing to overwrite %s' % path_out)
    path_out.write_bytes(tag_shot(path_in.read_bytes(), recipe))
    return path_out
