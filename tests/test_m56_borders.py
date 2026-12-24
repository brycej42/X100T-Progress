# SPDX-License-Identifier: GPL-2.0-or-later
"""M56 host tier: FILM BORDERS (mod/x100t_film_borders.c) compiled for the host with sanitizers on a full 4896 x 3264 plane,
the settings, recipe keys and menu definitions, and the recorded M56 evidence in reports/m56-prov (X100T_M56_FILM_BORDERS.md,
X100T_M56_CREATIVE_MENU.md). No emulator run, no camera."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_parser_host import host, parse  # noqa: E402,F401  (the sanitized parser harness and its fixture)
from x100t_dev import custom_run, fx_menu, memory_layout as ml, recipe_editor  # noqa: E402

BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/borders-host'
P = DEV / 'reports/m56-prov'
EVIDENCE = json.loads((P / 'm56.json').read_text())
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]
BASE = dict(v=1, name='F', film_simulation='Provia')


@pytest.fixture(scope='module')
def borders_host():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'borders_host.exe'
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined',
                           '-fno-sanitize-recover=undefined', f'-I{DEV / "mod"}', str(DEV / 'tests/host/borders_host.c'),
                           str(DEV / 'mod/x100t_film_borders.c'), '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def frame(exe, on, style, size, film=0, number=12):
    done = subprocess.run([str(exe), str(on), str(style), str(film), str(number), str(size[0]), str(size[1])],
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-1500:]
    keys = ('drawn', 'outside', 'inside', 'top', 'bottom', 'left', 'right', 'x0', 'y0', 'x1', 'y1')
    return dict(zip(keys, map(int, done.stdout.split())))


# ---------------- geometry ----------------
@pytest.mark.parametrize('size', SIZES)
def test_off_writes_nothing(borders_host, size):
    r = frame(borders_host, 0, 0, size)
    assert (r['drawn'], r['outside'], r['inside']) == (0, 0, 0)


@pytest.mark.parametrize('style', range(5))
@pytest.mark.parametrize('size', [SIZES[0], SIZES[1], SIZES[2]])
def test_frames_stay_in_the_saved_window(borders_host, style, size):
    r = frame(borders_host, 1, style, size)
    assert r['drawn'] == 1 + style and r['outside'] == 0 and r['inside'] > 0
    assert r['left'] == r['right'] and r['x0'] % 2 == 0 and r['x1'] % 2 == 0


@pytest.mark.parametrize('size', [SIZES[0], SIZES[1], SIZES[2]])
def test_documented_proportions(borders_host, size):
    """FujiMod's proportions (bands 8.5 % of the height, sides a fifth of a band; INSTANT 4 % of the shorter side and
    3.5 times that at the bottom; THIN BLACK 1.2 %), measured in the window."""
    for style in (0, 1):
        r = frame(borders_host, 1, style, size)
        h = r['y1'] - r['y0']
        band = h * 85 // 1000
        assert r['top'] == band and r['bottom'] == band
        assert abs(r['left'] - band // 5) <= 1
    r = frame(borders_host, 1, 2, size)
    t = min(r['x1'] - r['x0'], r['y1'] - r['y0']) * 4 // 100
    assert r['top'] == t and r['bottom'] == t * 7 // 2 and abs(r['left'] - t) <= 1
    r = frame(borders_host, 1, 3, size)
    t = max(2, min(r['x1'] - r['x0'], r['y1'] - r['y0']) * 12 // 1000)
    assert r['top'] == r['bottom'] == t and abs(r['left'] - t) <= 1
    r = frame(borders_host, 1, 4, size)
    assert r['left'] == r['right'] == 0             # 35-TO-120 never touches the sides


@pytest.mark.parametrize('film', [0, 3, 13, 20, 24, 99])
def test_edge_print_for_any_film_value_stays_in_the_window(borders_host, film):
    for style in (0, 1, 4):
        r = frame(borders_host, 1, style, SIZES[0], film=film, number=36)
        assert r['outside'] == 0


# ---------------- settings, recipes, menu ----------------
@pytest.mark.parametrize('fields', [dict(film_borders=a, film_borders_style=b) for a in ('off', 'on')
                                    for b in ('negative', 'slide', 'instant', 'thin', 'conversion')])
def test_every_border_setting_loads_whole(host, fields):
    result = parse(host, 'recipe', dict(BASE, **fields))
    assert (result['loaded'], result['partial'], result['refused']) == (1, 0, 0)


@pytest.mark.parametrize('fields', [dict(film_borders='On'), dict(film_borders=True), dict(film_borders_style='polaroid'),
                                    dict(film_borders_style='Negative'), dict(film_borders_style=0)])
def test_invalid_border_values_refuse_the_whole_recipe(host, fields):
    assert parse(host, 'recipe', dict(BASE, **fields))['refused'] == 1


def test_settings_and_menu_definitions():
    assert [fx_menu.setting_of(i) for i in (11, 12)] == [0x3fb, 0x3fc]
    label, icon, items = fx_menu.CREATIVE
    # M57 correction: DATE STAMP follows FILM BORDERS on CREATIVE EFFECTS, with its own page (group 0x18, setting 0x3f6).
    assert label == 'CREATIVE EFFECTS' and items[0] == ('FILM BORDERS', ((11, 'BORDERS', ('OFF', 'ON')),
                                                    (12, 'STYLE', ('35MM NEGATIVE', '35MM SLIDE', 'INSTANT', 'THIN BLACK', '35-TO-120'))))
    # M64 correction: MONOCHROMATIC COLOR's page (group 0x1d, setting 0x3f7) follows DATE STAMP's.
    assert fx_menu.PAGE_GROUPS[4:6] == (0x1a, 0x19) and fx_menu.PAGE_SETTINGS[4:6] == (0x3f4, 0x3f5)
    # M58 correction: NEGATIVE is value 17 (setting 0x3fd), with two choices.
    # M64 correction: eight pages; MONOCHROMATIC COLOR is values 18-19 (0x3fe-0x3ff).
    # M66 correction: nine pages (+ SETTING CONTROL); no page setting is an effect value or a policy (values 24-31).
    # M76 correction (2026-12-11): RENAME RECIPE (X100T_M76_RECIPE_NAMING.md): + its page group 0x15.
    # M87 correction (2026-12-23): CUSTOM SETTINGS BKT and CUSTOM SETTING NAMES (0x2e, 0x2f): twelve pages.
    assert len(set(fx_menu.PAGE_GROUPS)) == 12 and not set(fx_menu.PAGE_SETTINGS) & {fx_menu.setting_of(i) for i in (*range(20), *range(24, 32))}
    assert recipe_editor.EFFECTS['film_borders_style'] == ('negative', 'slide', 'instant', 'thin', 'conversion')
    assert '#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3}' in (DEV / 'mod/x100t_fx_settings.h').read_text()   # M82 correction (2026-12-16): + SMOOTH SKIN (three levels); M79 correction (2026-12-15): + VIGNETTE; M72 correction (2026-12-08): + half-step tone
    # M64 correction: UPDATE RECIPE (row 41) precedes CREATIVE EFFECTS while the card has a recipe.
    assert custom_run.CREATIVE_ROW == 42 and custom_run.CREATIVE_ROW_NO_LIBRARY == 38
    assert json.loads((DEV / 'src/x100t_dev/fx_value_extents.json').read_text())['unmeasured'] == []


def test_state_blocks():
    blocks = {b[2].split(' ')[0]: (b[0], b[1]) for b in ml.STATE_BLOCKS}
    # M57 correction: eight page slots (0x40) and 7 x 48-byte recipes; the blocks now end at +0x2ca0.
    assert blocks['x100t_fx_pages'] == (0x1500, 0x80) and blocks['x100t_fx_recipes'] == (0x2400, 0x170)     # M72 correction (2026-12-08): 7 x 52 in 0x170; M64 correction: 7 x 50; M65 correction: 16 page slots at +0x1500
    # M58 correction: x100t_fx_quality follows (+0x2ca0, 0x20). M87 correction: then the shooting options (+0x2cc0, 0x40).
    assert ml.check_state_blocks() == 0x2d00


# ---------------- recorded evidence ----------------
@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


def test_feature_inventory():
    old = json.loads((DEV / 'reports/m55-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    now = {r['name']: r['status'] for r in new['features']}
    assert new['milestone'] == 'M56' and new['total'] == 65
    assert {k for k, v in now.items() if v != {r['name']: r['status'] for r in old['features']}[k]} == {'FILM BORDERS'}
    assert now['FILM BORDERS'] == 'EMULATOR VERIFIED' and now['DATE STAMP'] == 'NOT IMPLEMENTED'
