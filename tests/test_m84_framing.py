# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 NATIVE FRAMING (X100T_M84_FRAMING.md, B-15): stock's live-view geometry table read from the X100T 1.11 image, the
eight resident call sites the opt-in framing build redirects, and mod/x100t_framing.c compiled for a 32-bit host
against a stub that copies the table's clips as 0x1143320 indexes them. The native runs are
reports/m84_tools/framing_runs.py.

M85 correction (2026-12-19): M84's own runs showed live view never calls 0x1143320, so M85 moved the framing hook to the
display composer's call at 0x13117a0 (mod/x100t_framing.c, tests/test_m85_framing.py, X100T_M85_FRAMING.md). The stock
facts about the 0x13a46d0 table stay checked here; the eight-site test and the host-harness tests of
x100t_framing_geometry were removed with that function (their M84 text: m59-experimental/m85/attempts/
test_m84_framing.before.py; M84's results stay in reports/m84-prov/framing)."""
import inspect
import os
import struct
from pathlib import Path

import pytest

from x100t_dev import still_effects

DEV = Path(__file__).resolve().parents[1]
TABLE, ENTRY, MODE = 0x13a46d0, 0x24, 0x1b0
LCD, FINDER = (0, 0, 720, 480), (0, 43, 1024, 682)


def clips(image):
    return [struct.unpack('<4H', image.read(TABLE + mode * MODE + index * ENTRY + 0xc, 8))
            for mode in range(3) for index in range(12)]


def test_stock_table_holds_the_live_view_clips(x100t):
    table = clips(x100t)
    # mode 0: LCD aspects 0-3, finder aspects 0-3, a 640-wide canvas's aspects 0-3 (m84-probe-b15-aspects observed
    # the LCD 3:2, 16:9 and 1:1 clips as the main plane's scanout clip)
    assert table[:12] == [(40, 0, 640, 480), LCD, (0, 37, 720, 405), (120, 0, 480, 480),
                          (0, 0, 1024, 768), FINDER, (0, 96, 1024, 576), (128, 0, 768, 768),
                          (0, 0, 640, 480), (0, 27, 640, 426), (0, 60, 640, 360), (80, 0, 480, 480)]
    assert set(table[12:24]) == {LCD, (0, 0, 1024, 768), (0, 0, 640, 480)}
    assert table[24:] == table[12:24]


def test_framing_is_opt_in():
    # M86 correction: M84 and M85 built framing only when asked (== '1'). M86 qualified it on the LCD and the finder and
    # made it part of the proposed default (X100T_M86_FRAMING.md); X100T_FRAMING=0 is the build without it.
    assert still_effects.FRAMING is (os.environ.get('X100T_FRAMING', '1') != '0')
    # the file is compiled and linked only in the framing build, so every other configuration's image is unchanged
    assert "*((DEV / 'mod/x100t_framing.c',) if FRAMING else ())" in inspect.getsource(still_effects.build)
