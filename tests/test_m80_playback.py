# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 native playback of the added aspects (X100T_M80_NATIVE_PLAYBACK.md): mod/x100t_playback.c compiled for a 32-bit
host against stubs that hold stock's allowed-pair rows read from the X100T 1.11 image, and the install sites checked
against the stock words. Host and static evidence only; the native runs are reports/m80_tools/playback_runs.py."""
import os
import struct
import subprocess
from pathlib import Path

import pytest

from x100t_dev import still_effects

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/playback-host'
TABLE = 0x1e947b4
ADDED = {'L 65:24': (4896, 1808), 'L 4:3': (4352, 3264), 'L 5:4': (4080, 3264), 'L 17:6': (4896, 1728),
         'L 2.35:1': (4896, 2080), 'L 7:6': (3808, 3264), 'M 65:24': (3456, 1280), 'M 4:3': (3072, 2304),
         'M 5:4': (2880, 2304), 'M 17:6': (3456, 1216), 'M 2.35:1': (3456, 1472), 'M 7:6': (2688, 2304),
         'S 65:24': (2496, 920), 'S 4:3': (2224, 1664), 'S 5:4': (2080, 1664), 'S 17:6': (2496, 880),
         'S 2.35:1': (2496, 1064), 'S 7:6': (1936, 1664)}
CODES = {'L': 8, 'M': 7, 'S': 6}


def stock_rows(image):
    rows, at = [], TABLE
    while True:
        w, h, code = struct.unpack('<HHI', image.read(at, 8))
        if w & 0x8000:
            return rows
        rows.append((w, h, code))
        at += 8


@pytest.fixture(scope='module')
def harness(x100t):
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'playback_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-O1', '-Wall', '-Werror',
                           str(DEV / 'tests/host/playback_host.c'), str(DEV / 'mod/x100t_playback.c'), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    rows = stock_rows(x100t)

    def ask(*commands):
        text = f'{len(rows)}\n' + ''.join(f'{w} {h}\n' for w, h, _ in rows) + ''.join(c + '\n' for c in commands)
        out = subprocess.run([str(exe)], input=text, capture_output=True, text=True, timeout=60)
        assert out.returncode == 0, out.stderr
        return out.stdout.split('\n')[:-1]
    return ask, rows


def test_stock_table_holds_only_the_stock_shapes(harness):
    _, rows = harness
    assert (4896, 3264, 8) in rows and (3456, 2304, 7) in rows and (2496, 1664, 6) in rows
    assert not any((w, h) in rows for w, h, _ in [(*s, 0) for s in ADDED.values()])
    assert len(rows) == 27          # four (0, 0) placeholders, 3:2, 16:9 and 1:1 at L/M/S/640, panoramas, (0, 0, 4)


def test_every_added_size_is_answered_as_its_stock_frame(harness):
    ask, _ = harness
    assert ask(*(f'allowed {w} {h}' for w, h in ADDED.values())) == ['1'] * len(ADDED)
    assert ask(*(f'code {w} {h} 9' for w, h in ADDED.values())) == [f'{CODES[k[0]]} {i + 1}' for i, k in enumerate(ADDED)]


@pytest.mark.parametrize('size', [(4896, 3272), (4900, 1808), (4896, 1810), (5000, 3264), (3264, 4896), (100, 100),
                                  (4896, 0), (0, 3264), (6400, 1440)])
def test_other_sizes_keep_stock_answers(harness, size):
    ask, rows = harness
    w, h = size
    stock = int((w, h) in [(a, b) for a, b, _ in rows])
    assert ask(f'allowed {w} {h}', f'class {w} {h}', f'code {w} {h} 9') == [str(stock), '0xdead', '9 1']


def test_stock_sizes_keep_the_stock_class_and_code(harness):
    ask, rows = harness
    for w, h, code in rows:
        if w and h:
            assert ask(f'class {w} {h}', f'code {w} {h} {code}') == ['0xdead', f'{code} 1']


def test_crops_are_classed_three_by_two(harness):
    ask, _ = harness
    assert set(ask(*(f'class {w} {h}' for w, h in ADDED.values()))) == {'0x18000'}


@pytest.mark.parametrize('source, target, expected', [
    ((4896, 1808), (3456, 2304), (3456, 1280)), ((4896, 1808), (2496, 1664), (2496, 920)),
    ((4896, 1808), (768, 512), (768, 280)), ((4352, 3264), (3456, 2304), (3072, 2304)),
    # M81 correction: M 65:24 to S now gives the added S 65:24 size, 2496x920, as an S capture writes it. M80's
    # shared-edge scaling gave 2496x928, a size no table lists; the JPEG encoder halts on it (0x1cb6b2c,
    # X100T_M81_NATIVE_RESIZE.md section 2).
    ((4352, 3264), (768, 512), (688, 512)), ((3456, 1280), (2496, 1664), (2496, 920)),
    ((4896, 3264), (3456, 2304), (3456, 2304)), ((3456, 1280), (3456, 2304), (3456, 2304))])
def test_resize_keeps_the_shared_edge(harness, source, target, expected):
    """Upstream's X-E2 sizes (65:24 L to 3456x1280, 2496x920, 768x280; 4:3 L to 3072x2304, 688x512); stock sizes and a
    target not below the crop's own frame pass the stock request through."""
    ask, _ = harness
    (w, h), (tw, th), (ew, eh) = source, target, expected
    rw, rh, columns, ow, oh, stride = map(int, ask(f'resize {w} {h} {tw} {th}')[0].split())
    assert (rw, rh, columns) == (ew, eh, ew)
    if (ew, eh) != (tw, th):
        assert (ow, oh, stride) == (ew, eh, ew)


def test_install_sites_hold_the_stock_calls(x100t):
    for site, (target, _) in still_effects.PLAYBACK_SITES.items():
        assert x100t.read(site, 4) == still_effects.bl(site, target), hex(site)
    assert set(still_effects.PLAYBACK_LINKS.values()) >= {t for t, _ in still_effects.PLAYBACK_SITES.values()}


def test_playback_hooks_follow_the_default():
    """M80-M83: crop RESIZE stalled, so the default install left playback stock (opt-in X100T_PLAYBACK=1).
    M84 (X100T_M84_PLAYBACK_DEFAULT.md): CROP qualified on all 18 added sizes in ARM and Thumb builds and on mixed cards,
    so the hooks are the default; X100T_PLAYBACK=0 is the explicit playback-disabled configuration."""
    assert still_effects.PLAYBACK is (os.environ.get('X100T_PLAYBACK', '1') != '0')
