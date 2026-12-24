# SPDX-License-Identifier: GPL-2.0-or-later
"""M79 Track C (X100T_M79_PLAYBACK_GEOMETRY.md): which JPEG field makes stock playback refuse a FINE+RAW pair.

    python reports/m79_tools/playback_variants.py QUAL_DIR

M78's two FINE+RAW pairs (same scene, manual focus, M500) differ in exactly three places: the main image's SOF height
(3264 / 1808), Exif PixelYDimension (0xa003) and the thumbnail's byte count. Each variant here changes one field in
place (same length, nothing else touched) and goes on an otherwise empty card as DCIM/100_FUJI/DSCF0001.JPG beside the
pair's RAF (stock geometry in both). Every run is stage A: stock firmware only, no mod. The keys open playback, the
information display, then the playback menu (the cursor's first row tells whether RAW CONVERSION is selectable) and
step down its rows; every step is a screenshot."""
import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
QUAL78 = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual78')
OUT = DEV / 'reports/m79-prov/playback'
J32 = QUAL78 / 'm78-c2-resize-32/save0/DSCF0001.JPG'
J6524 = QUAL78 / 'm78-c2-resize-6524/save0/DSCF0001.JPG'
RAF = QUAL78 / 'm78-c2-resize-32/save0/DSCF0001.RAF'
SCENE = QUAL78 / 'scene-m78-c2-resize-32.bmp'
D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
STEPS = (['R:100', 'P:playback_button', 'R:150', BACK, 'R:80', BACK, 'R:80', OK, 'R:80'] + [D, 'R:20'] * 6 +
         [BACK, 'R:60', BACK, 'R:60'])


def exif_y(data):
    """Offset of Exif PixelYDimension's LONG value (tag 0xa003 in the Exif IFD)."""
    base = data.find(b'Exif\0\0') + 6
    assert data[base:base + 2] == b'II'
    ifd0 = struct.unpack_from('<I', data, base + 4)[0]
    exif = None
    for i in range(struct.unpack_from('<H', data, base + ifd0)[0]):
        tag, _, _, value = struct.unpack_from('<HHII', data, base + ifd0 + 2 + 12 * i)
        if tag == 0x8769:
            exif = value
    for i in range(struct.unpack_from('<H', data, base + exif)[0]):
        entry = base + exif + 2 + 12 * i
        tag, kind, count, _ = struct.unpack_from('<HHII', data, entry)
        if tag == 0xa003:
            assert kind == 4 and count == 1
            return entry + 8
    raise ValueError('no PixelYDimension')


def main_sof(data):
    """Offset of the main image's SOF0 height (the last SOF0: thumbnail and preview come first)."""
    at = data.rfind(b'\xff\xc0')
    assert struct.unpack_from('>H', data, at + 7)[0] == 4896
    return at + 5


def variant(source, exif=None, sof=None):
    data = bytearray(source.read_bytes())
    if exif is not None:
        struct.pack_into('<I', data, exif_y(data), exif)
    if sof is not None:
        struct.pack_into('>H', data, main_sof(data), sof)
    return bytes(data)


VARIANTS = {
    'j32': (J32, None, None, True), 'j6524': (J6524, None, None, True),
    'j32-exif1808': (J32, 1808, None, True), 'j32-sof1808': (J32, None, 1808, True),
    'j6524-exif3264': (J6524, 3264, None, True), 'j6524-sof3264': (J6524, None, 3264, True),
    'j32-alone': (J32, None, None, False), 'j6524-alone': (J6524, None, None, False),
}


def main(qual):
    qual = Path(qual)
    OUT.mkdir(parents=True, exist_ok=True)
    qual.mkdir(parents=True, exist_ok=True)
    listing, record = [], {}
    for name, (source, exif, sof, with_raf) in VARIANTS.items():
        run = f'm79-c-{name}'
        jpeg = OUT / f'{name}.JPG'
        jpeg.write_bytes(variant(source, exif, sof))
        args = f'--sensor-scene {SCENE.as_posix()} --card-file DCIM/100_FUJI/DSCF0001.JPG={jpeg.as_posix()}'
        if with_raf:
            args += f' --card-file DCIM/100_FUJI/DSCF0001.RAF={RAF.as_posix()}'
        (qual / f'{run}-args.txt').write_text(args + '\n')
        (qual / f'{run}-steps.txt').write_text(' '.join(STEPS) + '\n')
        (qual / f'{run}-stage.txt').write_text('A\n')
        shutil.copyfile(SCENE, qual / f'scene-{run}.bmp')
        listing.append(run)
        record[run] = dict(source=source.name, source_frame=source.parent.parent.name, exif_y=exif, sof_height=sof,
                           raf=with_raf, jpeg_sha256=hashlib.sha256(jpeg.read_bytes()).hexdigest(), bytes=jpeg.stat().st_size)
    (qual / 'play79.txt').write_text('\n'.join(listing) + '\n')
    record['_raf'] = dict(path=str(RAF), sha256=hashlib.sha256(RAF.read_bytes()).hexdigest())
    (OUT / 'variants.json').write_text(json.dumps(record, indent=1) + '\n')
    print(len(listing), 'runs in', qual / 'play79.txt')


if __name__ == '__main__':
    main(sys.argv[1])
