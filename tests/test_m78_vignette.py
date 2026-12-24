# SPDX-License-Identifier: GPL-2.0-or-later
"""M78 host tier: VIGNETTE (X100T_M78_VIGNETTE.md). Taylor Chapman's tone-effects library with the VIGNETTE port and
ring dither of a private upstream change (head 4a9cc2f6), copied unchanged to adapted/upstream-m78/tone-effects, compiled for the
host with sanitizers: OFF does nothing, the corner falloff of each grade, a monotonic radial profile, no rings on a
flat field, the same bytes for any row split, the copied bytes unchanged, and the mod's integration (global value 22,
outside recipes and C1-C7, no menu row). No emulator run, no camera."""
import hashlib
import math
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
TONE = DEV / 'adapted/upstream-m78/tone-effects'
WORK = DEV / 'reports/vignette-host'
EV = {1: 1 / 3, 2: 2 / 3, 3: 1.0}       # the library's corner falloff wide open (tone_fx.c vignette_k)


def linear(code):
    return (code / 255.0) ** 2.2


@pytest.fixture(scope='module')
def exe():
    WORK.mkdir(parents=True, exist_ok=True)
    out = WORK / 'vignette_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', '-Wall', '-Werror', f'-I{TONE / "include"}',
                           str(DEV / 'tests/host/vignette_host.c'), str(TONE / 'tone_fx.c'), '-o', str(out)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return out


def call(exe, *args):
    done = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, (done.returncode, done.stderr[-1500:])
    return done.stdout


W, H = 4896, 3264                       # L 3:2, the window the encoder keeps for the X100T's native frame


def rows(exe, grade, y, wanted, w=W, h=H, split=0):
    """Lumas of the wanted rows of a flat w x h raster at luma y after the pass, and the set of chroma pairs seen."""
    out = [list(map(int, line.split())) for line in call(exe, 'flat', grade, w, h, y, split, *wanted).splitlines()]
    pairs = w // 2
    lumas, chroma = {}, set()
    for k, r in enumerate(wanted):
        line = []
        for y0, y1, cb, cr in out[k * pairs:(k + 1) * pairs]:
            line += [y0, y1]
            chroma.add((cb, cr))
        lumas[r] = line
    return lumas, chroma


def test_copied_sources_are_unchanged():
    sums = dict(line.split(' *')[::-1] for line in (TONE / 'SHA256SUMS').read_text().splitlines())
    for name, digest in sums.items():
        assert hashlib.sha256((TONE / name).read_bytes()).hexdigest() == digest, name
    assert sums['tone_fx.c'] == '31eab7a26d47746dc9dc5060d0ed0835189797abb28da6102530fe1398cf7585'   # a private upstream change blob b80b7618


def test_off_prepares_nothing(exe):
    assert call(exe, 'prepare', 0, 4896, 3264).split()[0] == '0'


@pytest.mark.parametrize('grade', [1, 2, 3])
def test_corner_falloff_and_monotonic_profile(exe, grade):
    y = 200
    wanted = [0, 1, 2, 3, H // 2 - 2, H // 2 - 1, H // 2, H // 2 + 1]
    lumas, chroma = rows(exe, grade, y, wanted)
    assert chroma == {(128, 128)}                       # neutral stays neutral
    center = sum(lumas[r][W // 2 - 2 + c] for r in wanted[4:] for c in range(4)) / 16
    corner = sum(lumas[r][c] for r in wanted[:4] for c in range(4)) / 16
    assert abs(center - y) <= 1.0
    measured = math.log2(linear(center) / linear(corner))
    assert abs(measured - EV[grade]) < 0.08, (grade, measured)
    # along the center rows, 32-pixel means never brighten from the center outward
    middle = [sum(lumas[r][c + d] for r in wanted[4:] for d in range(32)) / 128 for c in range(W // 2, W - 31, 32)]
    assert all(b <= a + 0.25 for a, b in zip(middle, middle[1:])), middle
    assert middle[0] - middle[-1] > 0


def test_flat_field_has_no_rings(exe):
    """a private upstream change's dither spreads each code step of the slow falloff over 4x4 cells: on a flat mid gray at STRONG the cell
    means along the center rows move by well under one code between neighbors (plain rounding steps a whole code)."""
    wanted = list(range(H // 2 - 2, H // 2 + 2))
    lumas, _ = rows(exe, 3, 180, wanted)
    cells = [sum(lumas[r][c + d] for r in wanted for d in range(4)) / 16 for c in range(0, W, 4)]
    steps = [abs(a - b) for a, b in zip(cells, cells[1:])]
    assert max(steps) < 1.0, max(steps)


def test_same_bytes_for_any_row_split(exe):
    whole = call(exe, 'flat', 2, 512, 96, 150, 0)
    for split in (1, 7, 48, 95):
        assert call(exe, 'flat', 2, 512, 96, 150, split) == whole


def test_mod_integration_is_a_native_effect_value():
    # M79 correction (2026-12-15, X100T_M79_NATIVE_VIGNETTE.md): M78 kept VIGNETTE as a global byte with no menu row
    # (FX_VIGNETTE_VALUE, 22 limits). M79 makes it effect value 22 with its own limit, so recipes and C1-C7 carry it and
    # CREATIVE EFFECTS lists it; the stored slot (22) and the grades (0-3) are those M78 wrote. The pipeline order is kept.
    settings_h = (DEV / 'mod/x100t_fx_settings.h').read_text()
    code = re.sub(r'/\*.*?\*/', '', settings_h, flags=re.S)
    assert 'FX_VIGNETTE_VALUE' not in settings_h and re.search(r'FX_TONE_SH,\s*FX_VIGNETTE,', code)
    assert re.search(r'#define FX_VIGNETTE_GRADES 4u', settings_h)
    assert re.search(r'FX_POLICY_FIRST 24u', settings_h)
    limits = re.search(r'#define FX_LIMITS \{([^}]*)\}', settings_h).group(1).split(',')
    assert len(limits) == 24 and limits[22].strip() == '4'      # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): + SMOOTH SKIN (value 23); VIGNETTE stays value 22 with four grades
    effects = (DEV / 'mod/x100t_still_effects.c').read_text()
    # M81 correction (2026-12-16, X100T_M81_SMOOTH_SKIN.md, X100T_M81_PIPELINE_MEMORY.md): M81 adds two calls that compile
    # to nothing unless their development defines are set: `PIPELINE(n);` after each stage (X100T_PIPELINE_MEMORY) and
    # `smooth_skin(...)` right before grain (X100T_SMOOTH_SKIN_LEVEL). They are removed from the text before the M78
    # check, which is otherwise unchanged; the M81 placement (after VIGNETTE, before grain) is asserted as well.
    assert '#define PIPELINE(stage) ((void)0)' in effects
    # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): smooth_skin() is always compiled now (a native setting, OFF
    # by default); its call stays at the same place, after VIGNETTE and before grain, which the next assertion keeps.
    assert '#define smooth_skin(view, pitch, request, width, height) ((void)0)' not in effects and 'static void smooth_skin(' in effects
    assert re.search(r'vignette\(view, pitch, request, width, height\);\s*PIPELINE\(2\);\s*'
                     r'smooth_skin\(view, pitch, request, width, height\);\s*PIPELINE\(3\);\s*grain\(', effects)
    effects = re.sub(r'\n[ \t]*(?:PIPELINE\(\d+\);|smooth_skin\(view, pitch, request, width, height\);)[ \t]*(?=\r?\n)', '', effects)
    assert 'chrome(view, width, height, pitch);\r\n        vignette(view, pitch, request, width, height);\r\n        grain(' in effects \
        or 'chrome(view, width, height, pitch);\n        vignette(view, pitch, request, width, height);\n        grain(' in effects
    from x100t_dev import fx_menu
    assert fx_menu.VIGNETTE_ROW == (22, 'VIGNETTE', ('OFF', 'WEAK', 'MEDIUM', 'STRONG'))
    assert fx_menu.VIGNETTE_ROW in fx_menu.CREATIVE[2] and fx_menu.setting_of(22) == 0x412
