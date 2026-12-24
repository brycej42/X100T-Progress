# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 RAF geometry (X100T_M81_RAF_GEOMETRY.md): mod/x100t_raf_geometry.c compiled for a 32-bit host against a stub
record writer, on synthetic record blocks laid out as the X100T 1.11 RAFs measured in M81 (ten records, RAFData last,
tag 0xC000, 21,984 bytes; header 0x01530000, sensor 4936/3296/4944 at +4, seven crop pairs at +0x10, aspect code at
+0xd4, JPEG height and width at +0x1388). The install site is checked against the stock word. Host and static evidence
only; the native captures are reports/m81_tools/raf_runs.py."""
import re
import struct
import subprocess
from pathlib import Path

import pytest

from x100t_dev import still_effects

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/raf-host'
RAFDATA = 21984
WIDE = {(65, 24): (1808, 1808), (17, 6): (1728, 1728), (47, 20): (2084, 2080)}   # sensor crop, JPEG crop at L


def rafdata(width=4896, height=3264, code=1, jpeg=(3264, 4896), header=0x01530000, length=RAFDATA):
    b = bytearray(length)
    struct.pack_into('<I', b, 0, header)
    struct.pack_into('<3I', b, 4, 4936, 3296, 4944)
    for pair in range(7):
        struct.pack_into('<2I', b, 0x10 + 8 * pair, width, height)
    b[0xd4] = code
    if length >= 0x1390:
        struct.pack_into('<2I', b, 0x1388, *jpeg)
        struct.pack_into('<I', b, 0x11e8, 0xfde5)
    return bytes(b)


def block(data, last_tag=0xc000, count=10, trailing=b''):
    """A record block as stock writes it: big-endian count, then tag, length, bytes; RAFData last."""
    out = struct.pack('>I', count)
    for tag in (0x100, 0x110, 0x111, 0x112, 0x113, 0x130, 0x131, 0x141, 0x9650)[:count - 1]:
        body = b'\0' * (36 if tag == 0x131 else 4)
        out += struct.pack('>HH', tag, len(body)) + body
    return out + struct.pack('>HH', last_tag, len(data)) + data + trailing


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'raf_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-O1', '-Wall', '-Werror', '-I', str(DEV / 'mod'),
                           str(DEV / 'tests/host/raf_host.c'), str(DEV / 'mod/x100t_raf_geometry.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr

    def run(data, ratio=(0, 0), name='case'):
        src, dst = WORK / f'{name}.in', WORK / f'{name}.out'
        src.write_bytes(data)
        out = subprocess.run([str(exe), str(src), str(dst), str(ratio[0]), str(ratio[1])], capture_output=True, text=True, timeout=60)
        assert out.returncode == 0, out.stderr
        return dst.read_bytes(), [int(v) for v in out.stdout.split()]
    return run


def fields(b):
    data = b[-RAFDATA:]
    pairs = [struct.unpack_from('<2I', data, 0x10 + 8 * p) for p in range(7)]
    return pairs, data[0xd4], struct.unpack_from('<2I', data, 0x1388)


@pytest.mark.parametrize('ratio', sorted(WIDE))
def test_wide_ratios_are_written_as_stock_letterbox(host, ratio):
    original = block(rafdata())
    out, report = host(original, ratio, f'wide{ratio[0]}x{ratio[1]}')
    crop_h, jpeg_h = WIDE[ratio]
    pairs, code, jpeg = fields(out)
    assert report[:4] == [1, 1, 0, 4896 | crop_h << 16]
    assert code == 2
    assert pairs == [(4896, 3264), (4896, crop_h), (4896, crop_h), (4896, 3264), (4896, crop_h), (4896, crop_h), (4896, crop_h)]
    assert jpeg == (jpeg_h, 4896)
    # nothing else in the block changes: directory, other records, and RAFData outside the written fields
    changed = [i for i in range(len(out)) if out[i] != original[i]]
    start = len(original) - RAFDATA
    allowed = set(range(start + 0x18, start + 0x20)) | set(range(start + 0x20, start + 0x28)) | \
        set(range(start + 0x30, start + 0x48)) | {start + 0xd4} | set(range(start + 0x1388, start + 0x138c))
    assert set(changed) <= allowed and len(out) == len(original)


def test_m_and_s_sizes_scale_the_jpeg_height(host):
    out, report = host(block(rafdata(jpeg=(2304, 3456))), (65, 24), 'm6524')
    assert report[1] == 1 and fields(out)[2] == (1280, 3456) and fields(out)[1] == 2
    out, report = host(block(rafdata(jpeg=(1664, 2496))), (17, 6), 's176')
    assert report[1] == 1 and fields(out)[2] == (880, 2496)


@pytest.mark.parametrize('ratio,reason', [((0, 0), 1), ((3, 2), 1), ((4, 3), 1), ((5, 4), 1), ((7, 6), 1)])
def test_stock_and_narrower_aspects_keep_stocks_record(host, ratio, reason):
    original = block(rafdata())
    out, report = host(original, ratio, f'keep{ratio[0]}x{ratio[1]}')
    assert out == original and report[1] == 0 and report[2] == reason


@pytest.mark.parametrize('name,data,reason', [
    ('short', rafdata(length=0x1300), 2),
    ('header', rafdata(header=0x01520000), 2),
    ('code16x9', rafdata(code=2), 3),
    ('width', rafdata(width=4800), 3),
    ('jpeg', rafdata(jpeg=(2760, 4896)), 3),
], ids=['short', 'header', 'code16x9', 'width', 'jpeg'])
def test_unexpected_rafdata_is_refused_unchanged(host, name, data, reason):
    original = block(data)
    out, report = host(original, (65, 24), name)
    assert out == original and report[1] == 0 and report[2] == reason


def test_pairs_that_differ_are_refused(host):
    b = bytearray(rafdata())
    struct.pack_into('<2I', b, 0x10 + 8 * 3, 4896, 3000)
    original = block(bytes(b))
    out, report = host(original, (65, 24), 'pairs')
    assert out == original and report[2] == 4


@pytest.mark.parametrize('name,blk', [
    ('not-last', block(rafdata(), trailing=b'\0\0\0\0')),
    ('other-tag', block(rafdata(), last_tag=0xc001)),
    ('truncated', block(rafdata())[:-8]),
], ids=['not-last', 'other-tag', 'truncated'])
def test_directories_without_a_final_rafdata_are_untouched(host, name, blk):
    out, report = host(blk, (65, 24), name)
    assert out == blk and report[2] == 7


def test_harness_bounds_copy_matches_the_mod():
    pattern = re.compile(r'int x100t_shape_bounds\(.*?\n}\n', re.S)
    mod = pattern.search((DEV / 'mod/x100t_shape.c').read_bytes().decode().replace('\r\n', '\n')).group(0)
    copy = pattern.search((DEV / 'tests/host/raf_host.c').read_text()).group(0)
    assert mod == copy


def test_install_site_holds_the_stock_call(x100t):
    assert still_effects.RAF_SITES == {0x1cb5d18: (0x1ca7998, 'x100t_raf_records')}
    assert still_effects.RAF_LINKS == {'STOCK_RAF_WRITE_RECORDS': 0x1ca7998}
    assert x100t.read(0x1cb5d18, 4) == still_effects.bl(0x1cb5d18, 0x1ca7998)
