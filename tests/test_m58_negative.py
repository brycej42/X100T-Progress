# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 host tier: NEGATIVE (mod/x100t_negative.c, and FILM BORDERS drawn for it in mod/x100t_film_borders.c) compiled
for the host with sanitizers on a full 4896 x 3264 plane; the original model (src/x100t_dev/negative_model.py), its
generated table, the settings, recipe key and menu row (X100T_M58_NEGATIVE.md). No emulator run, no camera."""
import random
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import fx_menu, negative_model as nm, recipe_editor  # noqa: E402

BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/negative-host'
W, H = 4896, 3264
PITCH = W * 2 + 64
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]


@pytest.fixture(scope='module')
def negative_host():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'negative_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', f'-I{DEV / "mod"}',
                           str(DEV / 'tests/host/negative_host.c'), str(DEV / 'mod/x100t_negative.c'),
                           str(DEV / 'mod/x100t_film_borders.c'), '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def call(exe, *args):
    done = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, (done.returncode, done.stderr[-1500:])
    return list(map(int, done.stdout.split()))


# ---------------- model ----------------
def test_generated_table_is_current():
    assert (DEV / 'mod/x100t_negative_table.generated.h').read_text() == nm.header_text()


def test_model_is_inverted_low_contrast_on_an_orange_base():
    t = nm.table()
    assert [t[ch][0] for ch in range(3)] == list(nm.BASE)          # the positive's black is clear film
    for ch in range(3):
        assert all(a >= b for a, b in zip(t[ch], t[ch][1:]))        # inverted: monotone, never rising
        assert t[ch][255] > 15                                       # the densest scan stays above the noise floor
    assert t[0][255] > t[1][255] > t[2][255] and t[0][0] > t[1][0] > t[2][0]     # orange: R > G > B throughout


@pytest.mark.parametrize('code', range(0, 256, 5))
def test_standard_inversion_returns_the_positive(code):
    t = nm.table()
    for ch in range(3):
        assert abs(nm.invert(t[ch][code], ch) - code) <= 6.0


def test_holes_are_near_white_and_brighter_than_the_base():
    y, cb, cr = nm.HOLE
    assert y > nm.to_y(*nm.BASE) and y >= 245 and abs(cb - 128) <= 4 and abs(cr - 128) <= 4


# ---------------- the C pass ----------------
def test_bit_exact_with_the_python_reference(negative_host):
    rng = random.Random(58)
    data = bytes(rng.randrange(256) for _ in range(4 * 20000))
    # every Y with neutral, extreme and random chroma, so clamping is exercised
    data += bytes(v for y in range(256) for cb, cr in ((128, 128), (0, 255), (255, 0), (0, 0), (255, 255)) for v in (y, 255 - y, cb, cr))
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'pairs.in').write_bytes(data)
    call(negative_host, 'pairs', WORK / 'pairs.in', WORK / 'pairs.out')
    assert (WORK / 'pairs.out').read_bytes() == nm.negate_packed(data)


@pytest.mark.parametrize('window', [(0, 0, W, H), (0, 252, W, 3012), (816, 0, 4080, H), (2, 1, 4, 2), (W - 2, H - 1, W, H)])
def test_only_the_window_changes(negative_host, window):
    pairs, outside, unchanged = call(negative_host, 'plane', *window, 0x58)
    x0, y0, x1, y1 = window
    assert pairs == (x1 - x0) // 2 * (y1 - y0) and outside == 0
    assert unchanged * 1000 <= pairs           # a random picture: almost every pair changes


@pytest.mark.parametrize('window', [(-2, 0, 8, 8), (0, -1, 8, 8), (8, 0, 8, 8), (0, 8, 8, 8), (1, 0, 8, 8), (0, 0, 7, 8)])
def test_bad_windows_refuse(negative_host, window):
    assert call(negative_host, 'plane', *window, 1) == [0, 0, 0]


# ---------------- FILM BORDERS on the negative ----------------
def pixel(plane, x, y):
    at = y * PITCH + (x & ~1) * 2
    return plane[at + (x & 1)], plane[at + 2], plane[at + 3]


def window(size):
    out_w, out_h = size
    x0, y0, x1, y1 = 0, 0, W, H
    if out_w * H > out_h * W:
        rows = W * out_h // out_w
        y0 = (H - rows) // 2
        y1 = y0 + rows
    elif out_w * H < out_h * W:
        cols = H * out_w // out_h & ~1
        x0 = (W - cols) // 2 & ~1
        x1 = x0 + cols
    return x0, y0, x1, y1


@pytest.mark.parametrize('style', range(5))
@pytest.mark.parametrize('size', [SIZES[0], SIZES[2]])
def test_frames_on_the_negative(negative_host, style, size):
    out = WORK / f'frame-{style}-{size[0]}x{size[1]}.bin'
    result, holes = call(negative_host, 'frame', style, *size, out)
    assert result == 1 + style
    assert holes > 0 if style in (0, 1, 4) else holes == 0
    plane = out.read_bytes()
    x0, y0, x1, y1 = window(size)
    hole = nm.HOLE
    picture = nm.negate_pair(118, 118, 128, 128, nm.table())
    centre = pixel(plane, (x0 + x1) // 2 & ~1, (y0 + y1) // 2)
    assert centre == (picture[0], picture[2], picture[3])                 # the picture itself is negated
    corner = pixel(plane, x0 + 2, y0 + 2)
    if style == 0:          # clear film base: the positive's black (Y 0) drawn, then negated, is the orange base
        base = nm.negate_pair(0, 0, 128, 128, nm.table())
        assert corner == (base[0], base[2], base[3])
        assert all(abs(a - b) <= 2 for a, b in zip(nm.to_rgb(base[0], base[2], base[3]), nm.BASE))
    found = sum(1 for y in range(y0, y1, 3) for x in range(x0, x1, 6) if pixel(plane, x, y) == hole)
    assert (found > 0) == (holes > 0)


def test_holes_without_negative_draw_nothing(negative_host):
    source = (DEV / 'mod/x100t_film_borders.c').read_text()
    assert 'if (!setup->negative' in source


# ---------------- settings, recipe key, menu ----------------
def test_settings_recipe_and_menu():
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    assert 'FX_NEGATIVE,' in header and '#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3}' in header   # M82 correction (2026-12-16): + SMOOTH SKIN (three levels); M79 correction (2026-12-15): + VIGNETTE; M72 correction (2026-12-08): + half-step tone
    assert fx_menu.setting_of(17) == 0x3fd
    assert recipe_editor.EFFECTS['negative'] == ('off', 'on')
    creative = fx_menu.CREATIVE[2]
    # M64 correction: + MONOCHROMATIC COLOR; M66 correction (2026-12-06): + SETTING CONTROL (default build)
    # M79 correction (2026-12-15): VIGNETTE's value row (22) follows SETTING CONTROL.
    # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): SMOOTH SKIN EFFECT's value row (23) follows VIGNETTE.
    assert [item[0] for item in creative] == ['FILM BORDERS', 17, 'DATE STAMP', 'MONOCHROMATIC COLOR', 'SETTING CONTROL', 22, 23]
    assert creative[1] == (17, 'NEGATIVE', ('OFF', 'ON'))
    recipes = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    assert '{"negative", leak_expired, FX_NEGATIVE}' in recipes


def test_still_pass_order():
    source = (DEV / 'mod/x100t_still_effects.c').read_text()
    body = source[source.index('if (x100t_fx[FX_NATIVE]) {\n        struct x100t_border_setup frame;'):]
    order = [body.index(k) for k in ('film_borders(view', 'negative(view', 'date_stamp(view')]
    assert order == sorted(order)
    # NEGATIVE is not idempotent: the once-per-capture window restarts when the RAF preview's pass ends
    tail = source[source.index('    lease_finish();'):]
    assert tail.index('preview.tick = TICK_REGISTER;') < tail.index('++x100t_fx[FX_RUNS];')
    assert 'if (preview.valid && *(unsigned int *)(request + 0xa0) == RAF_PREVIEW_WIDTH)' in tail
