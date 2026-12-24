# SPDX-License-Identifier: GPL-2.0-only
# complete_jpeg here is a Python port of the marker walk in FujiMod's emulator (crates/emulator-exr2-codecs, Jake Teton-Landis, GPL-2.0).
"""M86 B-28 (X100T_M86_RAW_CONVERSION.md): why the approved emulator stops RAW CONVERSION with "JPEG marker prefix is
invalid" while experimental builds 10 and 11 convert.

The camera reads a RAF's embedded preview (header word at 84: offset 148) from the 32-byte-aligned offset 128, writes
SOI at the start of its buffer and clears the file's own SOI. The decoder's input then holds SOI and twenty zero bytes
before the preview's first marker. The approved fork's codec_stream (fork/fujimod/crates/emulator-exr2-codecs/src/jpeg/
decoder.rs) removes only a sixteen-byte reservation, so its marker walk (complete_jpeg) meets a zero where a marker
prefix must be. Upstream b8b196406 ("Let RAW conversion's preview decode and copy scale run", in build 11's source
m85/src11) removes twenty bytes when bytes 2-21 are zero and byte 22 is 0xFF. The tests replay both rules on the
real RAF of reports/custom-run (the M68 scene RAF and M81's L 3:2 RAF) with a port of complete_jpeg's marker walk."""
import struct
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RAFS = [DEV / 'reports/custom-run/m52-c-raw-l32/DSCF0001.RAF', DEV / 'reports/custom-run/m81-raf-l32/DSCF0001.RAF']
APPROVED = DEV / 'fork/fujimod/crates/emulator-exr2-codecs/src/jpeg/decoder.rs'
BUILD11 = DEV.parents[2] / 'm59-experimental/m85/src11/crates/emulator-exr2-codecs/src/jpeg/decoder.rs'


def decoder_input(raf: Path) -> bytes:
    """The decoder's input for the RAF's preview, as the camera builds it (read from 128, SOI first, the file's SOI
    cleared)."""
    data = raf.read_bytes()
    offset, length = struct.unpack('>II', data[84:92])
    start = offset & ~31
    buffer = bytearray(data[start:offset + length])
    buffer[offset - start:offset - start + 2] = b'\0\0'
    buffer[0:2] = b'\xff\xd8'
    return bytes(buffer)


def approved_strip(source: bytes) -> bytes:
    """The approved fork's codec_stream: SOI and sixteen zero bytes."""
    if len(source) > 2 and source[:2] == b'\xff\xd8' and all(b == 0 for b in source[2:min(len(source), 18)]):
        return source[:2] + source[18:]
    return source


def upstream_strip(source: bytes) -> bytes:
    """Build 11's codec_stream: twenty bytes when bytes 2-21 are zero and byte 22 is a marker prefix, else sixteen."""
    if len(source) > 22 and source[:2] == b'\xff\xd8' and all(b == 0 for b in source[2:22]) and source[22] == 0xff:
        return source[:2] + source[22:]
    return approved_strip(source)


def complete_jpeg(data: bytes) -> bool:
    """A port of complete_jpeg's marker walk: True at EOI, ValueError where the Rust returns Err."""
    if data[:2] != b'\xff\xd8':
        raise ValueError('JPEG input has no SOI')
    position, scan = 2, False
    while position < len(data):
        if scan:
            while position < len(data) and data[position] != 0xff:
                position += 1
            if position == len(data):
                return False
        elif data[position] != 0xff:
            raise ValueError('JPEG marker prefix is invalid')
        while position < len(data) and data[position] == 0xff:
            position += 1
        if position == len(data):
            return False
        marker = data[position]
        position += 1
        if scan and (marker == 0 or 208 <= marker <= 215):
            continue
        if marker == 217:
            return True
        scan = False
        if marker in (0, 216):
            raise ValueError('JPEG marker is invalid')
        if marker == 1 or 208 <= marker <= 215:
            continue
        if position + 2 > len(data):
            return False
        size = int.from_bytes(data[position:position + 2], 'big')
        if size < 2:
            raise ValueError('JPEG marker length is invalid')
        if size > len(data) - position:
            return False
        position += size
        scan = marker == 218
    return False


@pytest.mark.parametrize('raf', RAFS, ids=lambda p: p.parent.name)
def test_the_preview_reaches_the_decoder_with_twenty_zero_bytes(raf):
    source = decoder_input(raf)
    assert source[:2] == b'\xff\xd8'
    assert source[2:22] == bytes(20)
    assert source[22] == 0xff


@pytest.mark.parametrize('raf', RAFS, ids=lambda p: p.parent.name)
def test_the_approved_rule_fails_with_the_runner_error(raf):
    with pytest.raises(ValueError, match='JPEG marker prefix is invalid'):
        complete_jpeg(approved_strip(decoder_input(raf)))


@pytest.mark.parametrize('raf', RAFS, ids=lambda p: p.parent.name)
def test_the_upstream_rule_yields_a_complete_jpeg(raf):
    assert complete_jpeg(upstream_strip(decoder_input(raf)))


def test_a_sixteen_byte_reservation_is_unchanged_by_the_upstream_rule():
    stream = b'\xff\xd8' + bytes(16) + b'\xff\xd9'
    assert upstream_strip(stream) == approved_strip(stream) == b'\xff\xd8\xff\xd9'


@pytest.mark.skipif(not APPROVED.exists() or not BUILD11.exists(), reason='decoder sources')
def test_the_sources_hold_the_two_rules():
    approved = APPROVED.read_text()
    build11 = BUILD11.read_text()
    assert 'source.len().min(18)' in approved and 'offset 148' not in approved
    assert 'offset 148' in build11
