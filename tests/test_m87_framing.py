# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 FRAMING STYLE (X100T_M87_FRAMING.md): BLACK is M85's crop; LINE and SEMI-TRANSPARENT leave the live view whole and mark
the crop inside stock's framing-grid calls; OFF leaves the live view alone. mod/x100t_framing.c is compiled for the host
(tests/host/framing_style_host.c). HOST ONLY: what the emulated screens show is tests/test_m87_evidence.py's."""
import re
import subprocess
from pathlib import Path

import pytest

from x100t_dev import shooting_menu, still_effects

DEV = Path(__file__).resolve().parents[1]
BIN = next(DEV.glob('llvm-mingw-*/bin'))
WORK = DEV / 'reports/m87-prov/host-framing'
BLACK, LINE, SEMI, OFF = range(4)
# M85's LCD crops (tests/test_m85_framing.py)
CROPS = {(65, 24): (0, 107, 720, 266), (4, 3): (40, 0, 640, 480), (5, 4): (60, 0, 600, 480), (17, 6): (0, 112, 720, 255),
         (47, 20): (0, 86, 720, 307), (7, 6): (80, 0, 560, 480)}
WHOLE = (0, 0, 720, 480)
GRIDS = {0x1c5a8c4: 0x1aa8bb0, 0x1c60d00: 0x1aa8bb0, 0x1c59b90: 0x1aa4f78, 0x1c5e410: 0x1aa4f78, 0x1c5a1a0: 0x1aa6d94, 0x1c5f874: 0x1aa6d94,
         0x1c5c454: 0x1aaa9cc, 0x1c62198: 0x1aaa9cc}
VIEWS = {0: (0, 0, 720, 480), 1: (0, 27, 640, 426), 2: (27, 0, 426, 640), 3: (0, 0, 640, 426)}      # the picture's place on each canvas


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    text = (DEV / 'mod/x100t_framing.c').read_text()
    for macro, model in (('PACKET_CLEAR', 'stock_clear'), ('PACKET_DRAW', 'stock_draw'), ('DISPLAY_RECORD', '&display_record')):
        text, count = re.subn(rf'#define {macro} 0x[0-9a-f]+u', f'#define {macro} ((unsigned int){model})', text)
        assert count == 1
    (WORK / 'framing_core.c').write_text(text)
    exe = WORK / 'framing_style_host.exe'
    done = subprocess.run([str(BIN / 'i686-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=undefined',
                           '-fsanitize-trap=undefined', '-Wall', '-Werror', '-Wno-int-to-pointer-cast', '-DX100T_FRAMING_STYLE', '-DX100T_FILM_ROLL',
                           f'-I{DEV / "mod"}', f'-I{WORK}', str(DEV / 'tests/host/framing_style_host.c'), '-static', '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]

    def ask(style, ratio, first=0, second=0, left=-1, hidden=0, view=0):
        done = subprocess.run([str(exe), *map(str, (style, *ratio, first, second, left, hidden, view))], capture_output=True, text=True, timeout=60)
        assert done.returncode == 0, done.stderr
        rows = [line.split() for line in done.stdout.splitlines()]
        out = dict(blocks=[tuple(map(int, r[1:])) for r in rows if r[0] == 'block'])
        out |= {r[0]: tuple(map(int, r[1:])) for r in rows if r[0] != 'block'}
        assert out['refused'] == (0,) and out['grid'] == (1,) and out['result'] == (first + second + 16,)      # stock's grid still runs, once
        return out
    return ask


def paint(blocks):
    screen = [[None] * 720 for _ in range(480)]
    for x, y, w, h, color, opacity in blocks:
        for row in range(y, y + h):
            for column in range(x, x + w):
                assert screen[row][column] is None                  # no pixel is blended twice
                screen[row][column] = (color, opacity)
    return screen


@pytest.mark.parametrize('ratio', CROPS)
def test_black_crops_and_draws_nothing(host, ratio):
    out = host(BLACK, ratio)
    assert out['clip'] == CROPS[ratio] and not out['blocks']


@pytest.mark.parametrize('ratio', CROPS)
def test_semi_transparent_darkens_exactly_the_black_area(host, ratio):
    out = host(SEMI, ratio)
    x, y, w, h = CROPS[ratio]
    assert out['clip'] == WHOLE and len(out['blocks']) == 2
    screen = paint(out['blocks'])
    for row in range(480):
        for column in range(0, 720, 1 if w < 720 else 97):
            inside = x <= column < x + w and y <= row < y + h
            assert screen[row][column] == (None if inside else (0, 50)), (row, column)


@pytest.mark.parametrize('ratio', CROPS)
def test_line_is_a_white_and_black_edge_outside_the_picture(host, ratio):
    out = host(LINE, ratio)
    x, y, w, h = CROPS[ratio]
    assert out['clip'] == WHOLE and len(out['blocks']) == 4
    screen = paint(out['blocks'])
    across = h < 480
    profile = [screen[row][360] for row in range(480)] if across else screen[240]
    low, high = (y, y + h) if across else (x, x + w)
    assert all(v is None for v in profile[low:high])
    assert profile[low - 4:low] == [(0, 100)] * 2 + [(255, 100)] * 2
    assert profile[high:high + 4] == [(255, 100)] * 2 + [(0, 100)] * 2
    assert all(v is None for v in profile[:low - 4] + profile[high + 4:])


@pytest.mark.parametrize('ratio', CROPS)
def test_off_is_stocks_live_view(host, ratio):
    out = host(OFF, ratio)
    assert out['clip'] == WHOLE and not out['blocks']


@pytest.mark.parametrize('style', range(4))
def test_stock_ratios_are_untouched(host, style):
    out = host(style, (0, 0))
    assert out['clip'] == WHOLE and not out['blocks']


@pytest.mark.parametrize('style', (LINE, SEMI))
def test_the_drawing_moves_with_stocks_grid(host, style):
    host(style, (4, 3), 12, 34)                                     # the model refuses a packet without the screen's own offset


@pytest.mark.parametrize('ratio', CROPS)
@pytest.mark.parametrize('view', (1, 2, 3))
def test_every_display_marks_the_same_part_of_the_picture(host, ratio, view):
    """The other displays' canvases: the picture between the strips has the ratio's share of the 3:2 picture, to a pixel, turned on the turned one."""
    left_x, top_y, w, h = VIEWS[view]
    (x, y, inner_w, inner_h), blocks = CROPS[ratio], host(SEMI, ratio, view=view)['blocks']
    across = (inner_h < 480) != (view == 2)
    near, far = blocks
    size = h if across else w
    share = inner_h / 480 if inner_h < 480 else inner_w / 720
    assert (near[:2], near[4:]) == ((left_x, top_y), (0, 50)) and (near[2] if across else near[3]) == (w if across else h)
    left, right = (near[3], far[3]) if across else (near[2], far[2])
    assert (far[1] - top_y if across else far[0] - left_x) + right == size and abs((size - left - right) - share * size) < 2 and abs(left - right) <= 1
    line = host(LINE, ratio, view=view)['blocks']
    assert len(line) == 4 and sorted(b[4] for b in line) == [0, 0, 255, 255]


@pytest.mark.parametrize('view', (1, 2, 3))
def test_the_counter_is_on_every_display(host, view):
    box, *strokes = host(OFF, (0, 0), left=36, view=view)['blocks']
    x, y, w, _ = VIEWS[view]
    assert box[:2] == (x + 84 * w // 720, y + 12) and box[2:] == (40, 32, 0, 50) and strokes


@pytest.mark.parametrize('style', (LINE, SEMI, OFF))
def test_nothing_is_drawn_over_the_optical_view(host, style):
    """Run m87-fr-return-6524 showed the lines and the counter there, off stock's bright frame."""
    for view in (1, 2, 3):
        assert host(style, (65, 24), left=23, view=view | 4)['blocks'] == []
    assert host(style, (65, 24), left=23, view=4)['blocks'] == host(style, (65, 24), left=23)['blocks'] != []


def test_the_optical_view_is_known_as_stock_knows_it(x100t):
    """Stock's own drawing loads the same record pointer and the same mode word."""
    assert [x100t.u32(a) for a in (0x1aa4f9c, 0x1aa4fa0, 0x1aa4fa4, 0x1aa4fb4)] == [0xe306371c, 0xe34030c9, 0xe5933000, 0xe5933118]


def test_the_pictures_place_is_stocks_grid(x100t):
    """Stock's 3:2 thirds on the finder's canvas, 168 and 310, are the thirds of 426 lines from line 27; on the upright one, columns."""
    def moves(function, value):
        return sum(x100t.u32(a) & 0xffff0fff == 0xe3a00000 | value for a in range(function, function + 0x1e00, 4))
    assert [27 + 426 * n // 3 - 1 for n in (1, 2)] == [168, 310] and [426 * n // 3 - 1 for n in (1, 2)] == [141, 283]
    assert moves(0x1aa4f78, 168) and moves(0x1aa6d94, 168) and moves(0x1aaa9cc, 141) and not moves(0x1aa8bb0, 168)


def test_the_grid_calls_are_stocks(x100t):
    for site, grid in GRIDS.items():
        word = x100t.u32(site)
        offset = (word & 0xffffff) - ((1 << 24) if word & 0x800000 else 0)
        assert word >> 24 == 0xeb and site + 8 + offset * 4 == grid
    assert x100t.u32(0x19ab950) == 0xe3a02070                       # the packet stock clears is 0x70 bytes
    assert x100t.u32(0x1aa8c20) == 0xe3003919 and x100t.u32(0x1aa8c24) == 0xe34f3f00      # resource 0xff000919


def test_framing_style_is_optional():
    sites = {site: target for site, (target, _) in still_effects.FRAMING_SITES.items() if target in GRIDS.values()}
    assert sites == (GRIDS if shooting_menu.FRAMING_STYLE or shooting_menu.FILM_ROLL else {})
    from m87_sources import sealed, without
    strip = lambda text: re.sub(r'/\*.*?\*/', '', text, flags=re.S).split()
    assert strip(without((DEV / 'mod/x100t_framing.c').read_text())) == strip(sealed('mod/x100t_framing.c'))


# FILM ROLL's FRAME COUNTER: '#' white at full opacity, 's' the darkened box
SHAPES = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abfgcd'}


@pytest.mark.parametrize('left', (0, 1, 7, 9, 10, 12, 24, 35, 36, 28))
def test_the_frame_counter_draws_the_frames_left(host, left):
    out = host(OFF, (0, 0), left=left)
    box, *strokes = out['blocks']
    x, y, w, h, color, opacity = box
    assert (x, y, h, color, opacity) == (84, 12, 32, 0, 50) and w == (40 if left >= 10 else 22) and len(strokes) <= 10
    screen = paint(strokes)                                         # strokes do not overlap, and stay on the box
    assert all(x <= a and y <= b and a + c <= x + w and b + d <= y + h and (e, f) == (255, 100) for a, b, c, d, e, f in strokes)
    for n, value in enumerate(str(left)):
        at, top = x + 5 + 18 * n, y + 5
        lit = lambda dx, dy: screen[top + dy][at + dx] is not None
        seen = ''.join(k for k, on in (('a', lit(6, 1)), ('b', lit(10, 5)), ('c', lit(10, 16)), ('d', lit(6, 20)), ('e', lit(1, 16)),
                                       ('f', lit(1, 5)), ('g', lit(6, 10))) if on)
        assert sorted(seen) == sorted(SHAPES[int(value)]), value


def test_the_frame_counter_goes_with_the_roll_or_its_own_switch(host):
    assert not host(OFF, (0, 0), left=-1)['blocks'] and not host(OFF, (0, 0), left=24, hidden=1)['blocks']


def test_the_frame_counter_lies_beside_every_line(host):
    """With LINE at each ratio the counter's box and the line may share pixels only where the line crosses the top left corner."""
    both = host(LINE, (65, 24), left=24)['blocks']
    assert len(both) > 4 and all(b[1] + b[3] <= 44 for b in both[:-4])
