# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: per-image geometry of a JPEG or RAF, decoded independently of the firmware (X100T_M75_RAW_JPEG_GEOMETRY.md,
X100T_M75_PREVIEW_METADATA_CORRECTION.md). Read only.

    python reports/m75_tools/image_geometry.py FILE [FILE...]        # one JSON line per file

Every encoded image is listed with its file offset, length, JPEG SOF size and, where an Exif block belongs to it, the
ExifImageWidth/Height (0xa002/0xa003) that block states, and whether they agree with the SOF ("consistent"). A JPEG
holds: the main image (its APP1 Exif describes it), the Exif IFD1 thumbnail and the FPXR (APP2) preview. A RAF holds:
the embedded JPEG (whose APP1 Exif describes the embedded JPEG itself, not the sensor) with its own thumbnail and
preview, and the CFA payload whose sensor dimensions (CFA header tag 0x100) are full-sensor by design."""
import json
import struct
import sys
from pathlib import Path


def sof(j):
    """(width, height) of the first SOF in a JPEG byte string, or None."""
    i = 2
    while i + 9 < len(j) and j[i] == 0xFF:
        m = j[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', j[i + 5:i + 9])
            return w, h
        if m == 0xDA:
            return None
        i += 2 + struct.unpack('>H', j[i + 2:i + 4])[0]
    return None


def segments(j):
    i, out = 2, []
    while i + 4 <= len(j) and j[i] == 0xFF:
        m = j[i + 1]
        n = struct.unpack('>H', j[i + 2:i + 4])[0]
        out.append((m, i, n))
        if m == 0xDA:
            break
        i += 2 + n
    return out


def tiff_ifd(t, at, end):
    """Entries {tag: (type, count, value_or_offset)} of the TIFF IFD at `at` in TIFF bytes t (endian from its header)."""
    e = '<' if t[:2] == b'II' else '>'
    n = struct.unpack(e + 'H', t[at:at + 2])[0]
    out = {}
    for k in range(n):
        o = at + 2 + 12 * k
        tag, typ, cnt = struct.unpack(e + 'HHI', t[o:o + 8])
        if typ == 3 and cnt == 1:
            val = struct.unpack(e + 'H', t[o + 8:o + 10])[0]
        else:
            val = struct.unpack(e + 'I', t[o + 8:o + 12])[0]
        out[tag] = (typ, cnt, val)
    nxt = struct.unpack(e + 'I', t[at + 2 + 12 * n:at + 6 + 12 * n])[0]
    return out, nxt


def exif(j):
    """Exif facts of one JPEG: ExifImageWidth/Height, and the IFD1 thumbnail's offset and length within the JPEG."""
    for m, o, n in segments(j):
        if m == 0xE1 and j[o + 4:o + 10] == b'Exif\0\0':
            base = o + 10
            t = j[base:o + 2 + n]
            e = '<' if t[:2] == b'II' else '>'
            ifd0, ifd1 = tiff_ifd(t, struct.unpack(e + 'I', t[4:8])[0], len(t))
            out = {}
            if 0x8769 in ifd0:
                sub, _ = tiff_ifd(t, ifd0[0x8769][2], len(t))
                out['exif_width'] = sub.get(0xa002, (0, 0, None))[2]
                out['exif_height'] = sub.get(0xa003, (0, 0, None))[2]
                out['exif_width_offset'] = None
            if ifd1:
                one, _ = tiff_ifd(t, ifd1, len(t))
                if 0x201 in one and 0x202 in one:
                    out['thumbnail'] = (base + one[0x201][2], one[0x202][2])
            return out
    return {}


def fpxr_previews(j):
    """Embedded JPEGs inside APP2 FPXR segments (stock's 320 x 240 preview stream), as (offset, length)."""
    out = []
    for m, o, n in segments(j):
        if m == 0xE2 and j[o + 4:o + 8] == b'FPXR':
            seg = j[o:o + 2 + n]
            k = seg.find(b'\xff\xd8\xff')
            if k >= 0:
                end = seg.rfind(b'\xff\xd9')
                out.append((o + k, (end + 2 if end > k else len(seg)) - k))
    return out


def describe_jpeg(j, at, role):
    """Rows for a JPEG at file offset `at`: the image itself (with its Exif claim) and its thumbnail and previews."""
    rows = []
    facts = exif(j)
    w, h = sof(j) or (None, None)
    row = dict(role=role, offset=at, length=len(j), sof=[w, h])
    if 'exif_width' in facts:
        row['exif'] = [facts['exif_width'], facts['exif_height']]
        row['consistent'] = row['exif'] == row['sof']
    rows.append(row)
    if 'thumbnail' in facts:
        o, n = facts['thumbnail']
        rows.append(dict(role=role + ' thumbnail', offset=at + o, length=n, sof=list(sof(j[o:o + n]) or (None, None))))
    for o, n in fpxr_previews(j):
        rows.append(dict(role=role + ' preview (FPXR)', offset=at + o, length=n, sof=list(sof(j[o:o + n]) or (None, None))))
    return rows


def describe(path):
    b = Path(path).read_bytes()
    if b[:16] == b'FUJIFILMCCD-RAW ':
        jo, jl, ho, hl, co, cl = struct.unpack('>6I', b[84:108])
        rows = describe_jpeg(b[jo:jo + jl], jo, 'RAF embedded JPEG')
        n = struct.unpack('>I', b[ho:ho + 4])[0]
        i, dims = ho + 4, None
        for _ in range(n):
            t, s = struct.unpack('>HH', b[i:i + 4])
            if t == 0x100 and s == 4:
                dims = struct.unpack('>HH', b[i + 4:i + 8])
            i += 4 + s
        rows.append(dict(role='RAF CFA payload', offset=co, length=cl,
                         sensor=[dims[1], dims[0]] if dims else None, samples=cl // 2))
        return dict(file=str(path), kind='RAF', images=rows)
    return dict(file=str(path), kind='JPEG', images=describe_jpeg(b, 0, 'main JPEG'))


def inconsistent(report):
    """Images whose own Exif dimensions disagree with their pixels."""
    return [r for r in report['images'] if r.get('consistent') is False]


def main():
    for path in sys.argv[1:]:
        print(json.dumps(describe(path)))


if __name__ == '__main__':
    main()
