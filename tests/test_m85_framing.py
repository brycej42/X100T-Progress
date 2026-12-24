# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 NATIVE FRAMING (X100T_M85_FRAMING.md, B-15): the live view's clip comes from the display composer FUN_013113b0,
which copies one entry of its geometry table into a descriptor and hands it to FUN_012054e4 through the call at
0x13117a0 (M84 found the geometry routine 0x1143320 is never called in live view). The opt-in framing build takes that
call. mod/x100t_framing.c is compiled for a 32-bit host against a stub composer and consumer (tests/host/framing_host.c)
fed with the table read from the X100T 1.11 image. Native runs: reports/m85_tools/framing_runs.py."""
import inspect
import os
import struct
import subprocess

import pytest

from x100t_dev import still_effects
from test_m80_playback import ADDED

from pathlib import Path
DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
MAIN, ENTRY, WINDOW = 0x1469524, 0x24, 0xfc
RATIOS = {'65:24': (65, 24), '4:3': (4, 3), '5:4': (5, 4), '17:6': (17, 6), '2.35:1': (47, 20), '7:6': (7, 6)}
ASPECT_3_2, LCD, EVF = 2, 0, 1
# the expected clips: the ratio's centered crop of the window, visible extent rounded up, odd pixel bottom / right
LCD_CLIPS = {'65:24': (0, 107, 720, 266), '4:3': (40, 0, 640, 480), '5:4': (60, 0, 600, 480),
             '17:6': (0, 112, 720, 255), '2.35:1': (0, 86, 720, 307), '7:6': (80, 0, 560, 480)}
EVF_CLIPS = {'65:24': (0, 194, 1024, 379), '4:3': (57, 43, 910, 682), '5:4': (85, 43, 853, 682),
             '17:6': (0, 203, 1024, 362), '2.35:1': (0, 166, 1024, 436), '7:6': (114, 43, 796, 682)}


def table(image):
    return [struct.unpack('<8I', image.read(MAIN + w * WINDOW + a * ENTRY, 32)) for w in range(3) for a in range(7)]


@pytest.fixture(scope='module')
def framing(x100t, tmp_path_factory):
    exe = tmp_path_factory.mktemp('framing') / 'framing_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-O1', '-Wall', '-Werror',
                           '-I', str(DEV / 'mod'), str(DEV / 'tests/host/framing_host.c'),
                           str(DEV / 'mod/x100t_framing.c'), '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    entries = table(x100t)

    def ask(*commands):
        text = ''.join(' '.join(map(str, e)) + '\n' for e in entries) + ''.join(c + '\n' for c in commands)
        out = subprocess.run([str(exe)], input=text, capture_output=True, text=True, timeout=60)
        assert out.returncode == 0, out.stderr
        return [tuple(int(v, 0) for v in line.split()) for line in out.stdout.split('\n')[:-1]]
    return ask, entries


def stock_clip(e, adjust=False):
    x, y, w, h, top, bottom, left, right = e
    if adjust and top == 0:
        top, left, right = 2, left + (left > 0), right + (left > 0)
    return (x + left, y + top, w - left - right, h - top - bottom)


def test_composer_table_holds_stock_framing(x100t):
    e = table(x100t)
    # LCD window: 4:3, 16:9, 3:2, 1:1 frame by margins only (top, bottom, left, right)
    assert e[0:4] == [(0, 0, 720, 480, 0, 0, 0, 0), (0, 0, 720, 480, 37, 38, 0, 0), (0, 0, 720, 480, 0, 0, 0, 0),
                      (0, 0, 720, 480, 0, 0, 120, 120)]
    assert e[7:11] == [(0, 43, 1024, 682, 0, 0, 0, 0), (0, 43, 1024, 682, 53, 53, 0, 0), (0, 43, 1024, 682, 0, 0, 0, 0),
                       (80, 0, 864, 768, 0, 0, 48, 48)]
    # stock's own clips as FUN_012054e4 publishes them: 16:9 (0, 37, 720, 405), 1:1 (120, 0, 480, 480), m84 scanout
    assert stock_clip(e[1]) == (0, 37, 720, 405) and stock_clip(e[3]) == (120, 0, 480, 480)


def test_the_framing_site_is_the_composer_call(x100t):
    assert still_effects.FRAMING_SITES == {0x13117a0: (0x12054e4, 'x100t_framing_compose')}
    assert still_effects.FRAMING_LINKS == {'STOCK_COMPOSE_LAYER': 0x12054e4}
    word = x100t.u32(0x13117a0)
    offset = (word & 0xffffff) - ((1 << 24) if word & 0x800000 else 0)
    assert word >> 24 == 0xeb and 0x13117a0 + 8 + offset * 4 == 0x12054e4
    assert 0x13113b0 <= 0x13117a0 < 0x131182c                     # inside the composer FUN_013113b0


def test_framing_is_opt_in():
    # M86 correction: M84 and M85 built framing only when asked (== '1'). M86 qualified it on the LCD and the finder and
    # made it part of the proposed default (X100T_M86_FRAMING.md); X100T_FRAMING=0 is the build without it.
    assert still_effects.FRAMING is (os.environ.get('X100T_FRAMING', '1') != '0')
    assert "*((DEV / 'mod/x100t_framing.c',) if FRAMING else ())" in inspect.getsource(still_effects.build)


@pytest.mark.parametrize('name', sorted(RATIOS))
def test_an_added_ratio_frames_only_the_three_two_entries(framing, name):
    ask, entries = framing
    cases = [(w, a, adj) for w in range(3) for a in range(7) for adj in (0, 1)]
    answers = ask('ratio %d %d' % RATIOS[name], *('layer %d %d %d' % c for c in cases))
    want = {LCD: LCD_CLIPS[name], EVF: EVF_CLIPS[name]}
    for (w, a, adj), clip in zip(cases, answers):
        e = entries[w * 7 + a]
        if not any(e[4:]) and w in want:                 # 3:2 and the other zero-margin entries of LCD / EVF
            x, y, cw, ch = want[w]
            if adj and y == e[1]:                         # narrower ratio: the composer's top 2 and widened sides
                x, y, cw, ch = x + 1, y + 2, cw - 2, ch - 2
            assert clip == (x, y, cw, ch), (w, a, adj, clip)
        else:                                             # framed by stock (16:9, 1:1, the third window): unchanged
            assert clip == stock_clip(e, adj), (w, a, adj)


def test_the_window_has_the_saved_jpeg_shape(framing):
    ask, _ = framing
    for name, ratio in RATIOS.items():
        jw, jh = ADDED[f'L {name}']
        for window in (LCD, EVF):
            (_, _, w, h), = ask('ratio %d %d' % ratio, f'layer {window} {ASPECT_3_2} 0')
            assert abs(w / h - jw / jh) / (jw / jh) < 0.006, (name, window, w, h)


def test_rounding_reproduces_stock_margins(framing):
    ask, entries = framing
    # stock's 16:9 margins on both windows and 1:1 on the LCD follow from the same rule applied to the 3:2 window
    assert ask('ratio 16 9', 'layer 0 2 0', 'layer 1 2 0', 'ratio 1 1', 'layer 0 2 0') == \
        [stock_clip(entries[1]), stock_clip(entries[8]), stock_clip(entries[3])]


def test_the_composer_adjustment_is_kept(framing):
    ask, _ = framing
    # a window flagged 0x162d80e == 2 turns a zero top into 2 and widens nonzero side margins by one
    assert ask('ratio 4 3', 'layer 0 2 1') == [(41, 2, 638, 478)]
    assert ask('ratio 65 24', 'layer 0 2 1') == [LCD_CLIPS['65:24']]


def test_no_ratio_leaves_every_layer_stock(framing):
    ask, entries = framing
    cases = [(w, a, adj) for w in range(3) for a in range(7) for adj in (0, 1)]
    answers = ask('ratio 0 0', *('layer %d %d %d' % c for c in cases), 'report')
    assert answers[:-1] == [stock_clip(entries[w * 7 + a], adj) for w, a, adj in cases]
    assert answers[-1][:2] == (len(cases), 0)
