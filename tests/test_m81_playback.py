# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 native RESIZE (X100T_M81_NATIVE_RESIZE.md, B-21): mod/x100t_playback.c compiled for a 32-bit host against stubs
holding stock's allowed-pair rows (0x1e947b4) and JPEG encoder size rows (0x1cbbe20) read from the X100T 1.11 image.
Host and static evidence; the native runs are reports/m81_tools/resize_trace.py."""
import struct

import pytest

from x100t_dev import still_effects
from test_m80_playback import ADDED, harness  # noqa: F401  (the M80 host fixture)

ENCODE_TABLE = 0x1cbbe20
STOCK_32 = {'L': (4896, 3264), 'M': (3456, 2304), 'S': (2496, 1664)}


def encode_rows(image):
    rows, at = [], ENCODE_TABLE
    while True:
        w, h, mode, index = struct.unpack('<HHIB', image.read(at, 9))
        if not w:
            return rows
        rows.append((w, h, mode, index))
        at += 12


@pytest.fixture(scope='module')
def encoder(harness, x100t):  # noqa: F811
    ask, _ = harness
    rows = encode_rows(x100t)

    def encode(*commands):
        return ask(*(f'erow {w} {h} {m} {i}' for w, h, m, i in rows), *commands)
    return encode, rows


def test_encoder_table_lists_no_added_size(encoder):
    _, rows = encoder
    assert len(rows) == 29
    assert not any((w, h) in ADDED.values() for w, h, _, _ in rows)
    assert (4896, 3264, 1, 5) in rows and (3456, 2304, 1, 6) in rows and (2496, 1664, 1, 7) in rows
    assert (768, 512, 1, 26) in rows


def test_added_sizes_take_their_stock_frame_index(encoder):
    encode, rows = encoder
    index = {(w, h): i for w, h, m, i in rows if m == 1}
    got = encode(*(f'encode {w} {h} 1' for w, h in ADDED.values()))
    assert got == [str(index[STOCK_32[k[0]]]) for k in ADDED]


def test_640_outputs_take_the_768_index(encoder):
    encode, _ = encoder
    outputs = [(768, 280), (688, 512), (640, 512), (768, 272), (768, 328), (592, 512)]
    assert encode(*(f'encode {w} {h} 1' for w, h in outputs)) == ['26'] * 6


@pytest.mark.parametrize('size', [(3456, 1288), (2496, 928), (4896, 1816), (768, 288), (100, 100), (0, 0)])
def test_other_sizes_keep_the_stock_index(encoder, size):
    encode, _ = encoder
    w, h = size
    assert encode(f'encode {w} {h} 1') == ['0']


def test_stock_sizes_and_other_modes_unchanged(encoder):
    encode, rows = encoder
    first = {}
    for w, h, m, i in rows:                 # stock answers the first matching row (1664 x 1664 is listed twice)
        first.setdefault((w, h, m), i)
    assert encode(*(f'encode {w} {h} {m}' for w, h, m, _ in rows)) == [str(first[(w, h, m)]) for w, h, m, _ in rows]
    assert encode('encode 3456 1280 2', 'encode 3456 1280 3') == ['0', '0']


def test_resize_outputs_are_added_sizes(harness):  # noqa: F811
    ask, _ = harness
    names = list(ADDED)
    for i, (w, h) in enumerate(ADDED.values()):
        letter = i // 6
        for target, (tw, th) in enumerate([(3456, 2304), (2496, 1664)], 1):
            out = ask(f'resize {w} {h} {tw} {th}')[0].split()
            if target > letter:
                assert (int(out[0]), int(out[1])) == ADDED[names[target * 6 + i % 6]]
            else:
                assert (int(out[0]), int(out[1])) == (tw, th)


def test_encoder_sites_hold_the_stock_calls(x100t):
    for site in (0x1cb6b08, 0x1cb6c60):
        assert still_effects.PLAYBACK_SITES[site] == (still_effects.ENCODE_SIZE_INDEX, 'x100t_playback_encode_index')
        assert x100t.read(site, 4) == still_effects.bl(site, still_effects.ENCODE_SIZE_INDEX)
