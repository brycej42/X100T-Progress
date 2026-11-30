# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 13: static boot-chain facts. Reads the verified firmware directly (host, no emulator): the X100T and X70
DAT hashes, the one-word ROM-header difference, the loader vector table and error self-loops. These are the evidence
behind X100T_M13_BOOT_CHAIN.md. No camera, no boot file."""
import hashlib
import struct
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
FW = DEV.parents[2] / 'workspace' / 'firmware'
X100T = FW / 'x100t/1.11/original/FPUPDATE.DAT'
X70 = FW / 'original/FPUPDATE.DAT'
X100T_SHA = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
X70_SHA = '7dd5b358a66f38d1fc7dad899a77d35fe4e6ed0edd0ed1d04fbca512d5dc8fd6'


def dat(path):
    if not path.exists():
        pytest.skip(f'{path} not present')
    return path.read_bytes()


def native(d, start, size):
    return bytes(b ^ 0xff for b in d[0x25c + start:0x25c + start + size])


def header(d):
    n = native(d, 0, 0x1000)
    return n[0:0x200] + n[0x800:0xa00]


def loader(d):
    return native(d, 0x40000, 0x40000)


def test_firmware_hashes_are_the_verified_updates():
    assert hashlib.sha256(dat(X100T)).hexdigest() == X100T_SHA
    assert hashlib.sha256(dat(X70)).hexdigest() == X70_SHA


def test_rom_boot_header_differs_in_exactly_one_word():
    th, xh = header(dat(X100T)), header(dat(X70))
    diffs = [i * 4 for i in range(len(th) // 4) if th[i * 4:i * 4 + 4] != xh[i * 4:i * 4 + 4]]
    assert diffs == [0x200]
    assert struct.unpack_from('<I', xh, 0x200)[0] == 0x04010001
    assert struct.unpack_from('<I', th, 0x200)[0] == 0x04040001
    # Same boot magic on both.
    assert struct.unpack_from('<I', th, 0)[0] == 0x00ffaa55


def test_loader_is_the_located_image_and_differs_from_x70():
    tl, xl = loader(dat(X100T)), loader(dat(X70))
    assert hashlib.sha256(tl).hexdigest().startswith('90ecb72c')
    assert sum(1 for i in range(len(tl)) if tl[i] != xl[i]) == 5351


def test_loader_has_the_error_self_loops_and_reset_vector():
    tl = loader(dat(X100T))
    for a in (0x1f40, 0x1f80, 0x1fb8, 0x2000):
        assert struct.unpack_from('<I', tl, a)[0] == 0xeafffffe, hex(a)
    # reset vector target
    assert struct.unpack_from('<I', tl, 0x20)[0] == 0x1800
