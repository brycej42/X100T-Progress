# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: the X100T 1.11 tone gain grid decode and the half-step contract (X100T_M71_EXTENDED_TONE.md). Static: the
verified stock image only; nothing is executed."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(DEV / 'reports'))
from x100t_dev import stock_image  # noqa: E402
from m71_tools.gain_grid import ORDER, blend, grid, key  # noqa: E402

IMG = stock_image.load('x100t-111')
N, ROWS = grid(IMG)


def test_grid_shape_and_keys():
    assert N == 236
    assert all(k in ROWS for k in range(100))
    assert all(len(r) == 22 for r in ROWS.values())
    assert ROWS[key(0, 0, 1)][21] == 0x200


def test_every_recorded_m70_word_set_is_one_grid_entry():
    words = json.loads((DEV / 'reports/m70-prov/measure/isp-words.json').read_text())
    expect = {'m70-i-base': 1, 'm70-i-hl-2': 41, 'm70-i-hl-1': 21, 'm70-i-hl+1': 61, 'm70-i-hl+2': 81,
              'm70-i-sh-2': 9, 'm70-i-sh-1': 5, 'm70-i-sh+1': 13, 'm70-i-sh+2': 17}
    for rec in words:
        if rec['run'] not in expect:
            continue
        vals = []
        for a in range(0xFFF44108, 0xFFF44134, 4):
            x = int(rec['gain_table'][f'{a:#x}'], 16)
            vals += [x & 0x1FFF, (x >> 16) & 0x1FFF]
        assert [k for k, r in ROWS.items() if r == vals] == [expect[rec['run']]], rec['run']


def test_blend_rule_endpoints_and_rounding():
    a, b = [0x300, 0x2a8, 0x200], [0x324, 0x312, 0x200]
    assert blend(a, b, 0) == a and blend(a, b, 128) == b
    assert blend([0x2a8], [0x312], 64) == [0x2a8 + ((0x6a * 64 + 0x40) >> 7)]
    assert blend([0x312], [0x2a8], 64) == [(0x312 + ((-0x6a * 64 + 0x40) >> 7)) & 0xFFFF]


def test_half_steps_lie_between_neighbors_in_13_bits():
    for v in range(4):
        for lo, hi in zip((-2, -1, 0, 1), (-1, 0, 1, 2)):
            for a, b in ((ROWS[key(lo, 0, v)], ROWS[key(hi, 0, v)]), (ROWS[key(0, lo, v)], ROWS[key(0, hi, v)])):
                h = blend(a, b, 64)
                assert all(min(x, y) <= z <= max(x, y) <= 0x1FFF for x, y, z in zip(a, b, h))


def test_each_entry_is_its_hl_or_sh_projection_field_by_field():
    for v in range(4):
        for hl in ORDER:
            for sh in ORDER:
                r = ROWS[key(hl, sh, v)]
                for i in range(22):
                    assert r[i] in (ROWS[key(hl, 0, v)][i], ROWS[key(0, sh, v)][i])
