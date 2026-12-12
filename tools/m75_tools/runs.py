# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: experimental-emulator runs for SHAPE & ASPECT (X100T_M75_*.md).

    python reports/m75_tools/runs.py setup QUAL_DIR GROUP

Scenes: m75-geometry (reports/m75-prov/scenes, hard-linked per run) or an M70 scene. Manual focus throughout
(X100T_M74_RAW_INTEGRITY.md); exposure M500 (1/500 s, f/8, ISO 200) unless stated. Helpers from M70/M74."""
import json
import os
import shutil
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m70_tools import runs as m70  # noqa: E402
from m70_tools.runs import M500, D, OK, BACK  # noqa: E402
from m74_tools import runs as m74  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
RUN_ONE = (Path(__file__).parent / 'run-one.sh.in').read_bytes()
SCENES = DEV / 'reports/m75-prov/scenes'
MF = m74.MF
U = 'P:selector.up::4'
GROUPS, ARGS, PLANS = {}, {}, {}


def probe_peek(plan):
    sym = json.loads((DEV / 'reports' / plan / 'plan.json').read_text())['symbols']
    return [f'PEEK:{sym["x100t_shape_probe"]:#x}:{16 + 4 * 332}']


# Exploration: SHOOTING MENU 1 rows, then the list of its row 3 (IMAGE SIZE in M67's runs), every option screenshot.
GROUPS['explore'] = {
    'm75-x-menu1': ('A', 'm75-geometry', ['R:100', OK, 'R:50'] + [D, 'R:20'] * 8 + [BACK, 'R:30']),
    'm75-x-size': ('A', 'm75-geometry', ['R:100', OK, 'R:50', D, D, D, 'R:20', OK, 'R:50'] + [D, 'R:20'] * 9 + [BACK, 'R:30', BACK, 'R:30']),
}
# m75-x-size opened row 3, IMAGE QUALITY (FINE, NORMAL, FINE+RAW, NORMAL+RAW, RAW; the cursor wraps). IMAGE SIZE is row 2.
GROUPS['explore2'] = {
    'm75-x-size2': ('A', 'm75-geometry', ['R:100', OK, 'R:50', D, D, 'R:20', OK, 'R:50'] + [D, 'R:20'] * 10 + [BACK, 'R:30', BACK, 'R:30']),
}

# m75-x-size2: IMAGE SIZE (row 2) is one list of nine: L 3:2, L 16:9, L 1:1, M 3:2, M 16:9, M 1:1, S 3:2, S 16:9, S 1:1.
SIZES = ['L3:2', 'L16:9', 'L1:1', 'M3:2', 'M16:9', 'M1:1', 'S3:2', 'S16:9', 'S1:1']


def size(label):
    """IMAGE SIZE from a menu opened on its first row (no earlier menu change in the run)."""
    return [OK, 'R:50', D, D, OK, 'R:50'] + [D] * SIZES.index(label) + [OK, 'R:50', BACK, 'R:50']


def quality(row):
    """IMAGE QUALITY row (0 FINE, 1 NORMAL, 2 FINE+RAW, 3 NORMAL+RAW, 4 RAW), menu reopens on IMAGE SIZE if it was changed."""
    return [OK, 'R:50', D, D, D, OK, 'R:50'] + [D] * row + [OK, 'R:50', BACK, 'R:50']


def capture(stage, settings, peek=(), plan=None):
    return (stage, 'm75-geometry', ['R:100'] + list(M500) + MF + list(settings) + ['R:100'] + list(peek) +
            ['SHOT', 'R:100', 'SAVE'] + list(peek))


PROBE_PLAN = 'm75-prov/plan-probe'
GROUPS['ref'] = {}
for _label in ('L3:2', 'L16:9', 'L1:1'):
    _n = _label.replace(':', 'x')
    GROUPS['ref'][f'm75-r-a-{_n}'] = capture('A', size(_label) if _label != 'L3:2' else [])
    GROUPS['ref'][f'm75-r-p-{_n}'] = capture('G', size(_label) if _label != 'L3:2' else [], probe_peek(PROBE_PLAN))
    PLANS[f'm75-r-p-{_n}'] = PROBE_PLAN

# ui_input_settings (0xca2704; M74 read its drive word +0x0c): which words change with IMAGE SIZE, all nine choices
UIS = ['PEEK:0xca2704:0x100']
GROUPS['uis'] = {f"m75-u-{_l.replace(':', 'x')}": ('A', 'm75-geometry', ['R:100'] + (size(_l) if _l != 'L3:2' else []) + ['R:50'] + UIS) for _l in SIZES}

# First 65:24 (development plan, fixed ratio over stock 3:2; X100T_M75_XPAN_CAPTURE.md)
XPAN1 = 'm75-prov/plan-xpan1'
GROUPS['xpan1'] = {}
for _label in ('L3:2', 'M3:2', 'S3:2', 'L16:9'):
    _n = f"m75-x1-{_label.replace(':', 'x')}"
    GROUPS['xpan1'][_n] = capture('G', size(_label) if _label != 'L3:2' else [], probe_peek(XPAN1))
    PLANS[_n] = XPAN1

GROUPS['ref2'] = {f"m75-r-a-{_l.replace(':', 'x')}": capture('A', size(_l)) for _l in ('M3:2', 'S3:2')}

# 65:24 with the Exif rewrite and stock-margin small images; L also plays back (with the info display), returns to
# shooting and shoots again (X100T_M75_XPAN_CAPTURE.md)
XPAN2 = 'm75-prov/plan-xpan2'
PLAYBACK = ['P:playback_button', 'R:150', 'P:disp_back_button', 'R:80', 'P:disp_back_button', 'R:80', 'P:playback_button',
            'R:150', 'SHOT', 'R:100', 'SAVE']
GROUPS['xpan2'] = {}
for _label in ('L3:2', 'M3:2', 'S3:2', 'L16:9', 'L1:1'):
    _n = f"m75-x2-{_label.replace(':', 'x')}"
    _stage, _scene, _steps = capture('G', size(_label) if _label != 'L3:2' else [], probe_peek(XPAN2))
    GROUPS['xpan2'][_n] = (_stage, _scene, _steps + (PLAYBACK if _label == 'L3:2' else []))
    PLANS[_n] = XPAN2

# M75 native IMAGE SIZE ratios (default plan; X100T_M75_XPAN_CAPTURE.md): the picker lists each size's stock choices,
# then its 65:24, 4:3 and 5:4.
NATIVE = 'm75-prov/plan-size2'
NSIZES = [f'{_s}{_r}' for _s in 'LMS' for _r in ('3:2', '16:9', '1:1', '65:24', '4:3', '5:4')]


def nsize(label):
    """IMAGE SIZE from a menu opened on its first row, on the native list."""
    return [OK, 'R:50', D, D, OK, 'R:50'] + [D] * NSIZES.index(label) + ['R:20', OK, 'R:50', BACK, 'R:50']


def native_peek(plan):
    sym = json.loads((DEV / 'reports' / plan / 'plan.json').read_text())['symbols']
    return [f'PEEK:{sym["x100t_shape_report"]:#x}:16', f'PEEK:{sym["x100t_shape_ratio"]:#x}:4', 'PEEK:0xca2704:0x80']


REOPEN = [OK, 'R:50', D, D, 'R:30', OK, 'R:60', BACK, 'R:30', BACK, 'R:30']
GROUPS['native1'] = {
    'm75-n-list': ('G', 'm75-geometry', ['R:100', OK, 'R:50', D, D, OK, 'R:50'] + [D, 'R:20'] * 18 + [BACK, 'R:30', BACK, 'R:30']),
}
PLANS['m75-n-list'] = NATIVE
for _label in ('L65:24', 'M4:3', 'S5:4', 'L4:3', 'L5:4', 'M65:24', 'S65:24'):
    _n = f"m75-n-{_label.replace(':', 'x')}"
    _stage, _scene, _steps = capture('G', nsize(_label), native_peek(NATIVE))
    GROUPS['native1'][_n] = (_stage, _scene, _steps + REOPEN + native_peek(NATIVE))
    PLANS[_n] = NATIVE
GROUPS['native2'] = {_n.replace('m75-n-', 'm75-n2-'): _v for _n, _v in GROUPS['native1'].items()}
for _n in GROUPS['native2']:
    PLANS[_n] = NATIVE

# Track C on the native build: persistence across a power cycle (the ratio from the settings file), RAW+JPEG (the RAF
# must not be cropped), effects in the cropped frame (FILM BORDERS, DATE STAMP, grain via the card's settings file),
# CONTINUOUS and FILM SIMULATION BKT (X100T_M75_ASPECT_RATIOS.md, X100T_M75_RAW_JPEG_GEOMETRY.md).
CARDS = {}
ASPECT_AT = 452                                       # fx_settings_file.aspect (after policies at 448)


def fxsets(values, aspect=0):
    """A format 3 record (struct fx_settings_file): the current set (7) present with values, and the aspect word."""
    b = bytearray(512)
    struct.pack_into('<8I', b, 0, 0x54535846, 3, 1, 512, 8, 52, 20, 0)
    struct.pack_into('<I', b, 32 + 52 * 7, 1)
    for index, value in values.items():
        b[36 + 52 * 7 + index] = value
    struct.pack_into('<I', b, ASPECT_AT, aspect)
    struct.pack_into('<I', b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def size_after_quality(label):
    """IMAGE SIZE when the menu reopens on IMAGE QUALITY (row 3)."""
    return [OK, 'R:50', U, OK, 'R:50'] + [D] * NSIZES.index(label) + ['R:20', OK, 'R:50', BACK, 'R:50']


PEEK_N = native_peek(NATIVE)
FX_STATE = ['PEEK:0x5f0000:0x200']
BORDERS, BORDER_STYLE, STAMP, GRAIN_ROUGHNESS, GRAIN_SIZE = 11, 12, 13, 0, 1
GROUPS['c1'] = {
    'm75-c-persist': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + ['R:100'] + PEEK_N +
                      ['SHOT', 'R:100', 'SAVE', 'R:200'] + m74.POWER_CYCLE + ['R:100'] + list(M500) + MF + ['R:100'] +
                      PEEK_N + ['SHOT', 'R:100', 'SAVE'] + PEEK_N),
    'm75-c-raw-0': capture('G', quality(2), PEEK_N),
    'm75-c-raw-1': capture('G', quality(2) + size_after_quality('L65:24'), PEEK_N),
    'm75-c-raw-a': capture('A', quality(2)),
    'm75-c-fx-0': capture('G', [], PEEK_N + FX_STATE),
    'm75-c-fx-1': capture('G', [], PEEK_N + FX_STATE),
    'm75-c-cont': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + m74.drive(1) + ['R:100'] + PEEK_N +
                   m74.HOLD + ['UNTILJPG:2:3000', 'SAVE'] + PEEK_N),
    'm75-c-fbkt': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + m74.drive(4) + ['R:100'] + PEEK_N +
                   ['SHOT', 'UNTILJPG:3:3000', 'SAVE'] + PEEK_N),
}
for _n in GROUPS['c1']:
    if _n != 'm75-c-raw-a':
        PLANS[_n] = NATIVE
_fx = {BORDERS: 1, BORDER_STYLE: 0, STAMP: 1, GRAIN_ROUGHNESS: 2, GRAIN_SIZE: 1}
CARDS['m75-c-fx-0'] = fxsets(_fx, 0)
CARDS['m75-c-fx-1'] = fxsets(_fx, 1)
ARGS['m75-c-fbkt'] = ' --face-results empty'          # M74: the bracket's completion waits on face detection

# Resumed M75 (X100T_M75_PREVIEW_METADATA_CORRECTION.md): plan-size3 makes Exif follow each image's own crop decision.
# m75-c-raw-1 (plan-size2) is the reproducer: its RAF preview Exif said 1920 x 712 over 1920 x 1280 pixels.
NATIVE3 = 'm75-prov/plan-size3'
PEEK3 = [f'PEEK:{json.loads((DEV / "reports" / NATIVE3 / "plan.json").read_text())["symbols"]["x100t_shape_report"]:#x}:28'] + native_peek(NATIVE3)[1:]
TWO = ['SHOT', 'R:100', 'SAVE', 'R:50']
GROUPS['meta'] = {
    'm75-m-L6524-play': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + ['R:100'] + PEEK3 + TWO + TWO +
                         PLAYBACK + PEEK3),
    'm75-m-raw-L32': capture('G', quality(2), PEEK3),
    'm75-m-raw-L6524': capture('G', quality(2) + size_after_quality('L65:24'), PEEK3),
    'm75-m-raw-L43': capture('G', quality(2) + size_after_quality('L4:3'), PEEK3),
    'm75-m-raw-L54': capture('G', quality(2) + size_after_quality('L5:4'), PEEK3),
    'm75-m-raw-M54': capture('G', quality(2) + size_after_quality('M5:4'), PEEK3),
    'm75-m-S43': capture('G', nsize('S4:3'), PEEK3),
    'm75-m-M54': capture('G', nsize('M5:4'), PEEK3),
    # L 65:24, then stock L 16:9 (two up from L 65:24), then stock L 1:1 (one down): the ratio must turn off
    'm75-m-switch': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + ['R:100'] + TWO +
                     [OK, 'R:50', OK, 'R:50', U, 'R:20', U, 'R:20', OK, 'R:50', BACK, 'R:50'] + PEEK3 + TWO +
                     [OK, 'R:50', OK, 'R:50', D, 'R:20', OK, 'R:50', BACK, 'R:50'] + PEEK3 + TWO + PEEK3),
    'm75-m-persist': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + ['R:100'] + PEEK3 +
                      ['SHOT', 'R:100', 'SAVE', 'R:200'] + m74.POWER_CYCLE + ['R:100'] + list(M500) + MF + ['R:100'] +
                      PEEK3 + ['SHOT', 'R:100', 'SAVE'] + PEEK3),
    'm75-m-fx': capture('G', [], PEEK3 + FX_STATE),
    'm75-m-fbkt': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + m74.drive(4) + ['R:100'] + PEEK3 +
                   ['SHOT', 'UNTILJPG:3:3000', 'SAVE'] + PEEK3),
}
for _n in GROUPS['meta']:
    PLANS[_n] = NATIVE3
CARDS['m75-m-fx'] = fxsets(_fx, 1)
ARGS['m75-m-fbkt'] = ' --face-results empty'

# plan-size5: Exif and crop share one size predicate (plan-size3's per-image decisions reached each Exif one shot
# late, kept as m75-m-*). Same runs as 'meta', the S and M added sizes on RAW+JPEG too, and a footer list.
NATIVE5 = 'm75-prov/plan-size5'
PEEK5 = [f'PEEK:{json.loads((DEV / "reports" / NATIVE5 / "plan.json").read_text())["symbols"]["x100t_shape_report"]:#x}:32'] + native_peek(NATIVE5)[1:]


def _swap(steps):
    out = []
    for step in steps:
        if step == PEEK3[0]:
            out.append(PEEK5[0])
        elif step in PEEK3[1:]:
            out.append(PEEK5[PEEK3.index(step)])
        else:
            out.append(step)
    return out


GROUPS['meta5'] = {_n.replace('m75-m-', 'm75-p-'): (_v[0], _v[1], _swap(_v[2])) for _n, _v in GROUPS['meta'].items()}
GROUPS['meta5']['m75-p-raw-S6524'] = capture('G', quality(2) + size_after_quality('S65:24'), PEEK5)
GROUPS['meta5']['m75-p-raw-S43'] = capture('G', quality(2) + size_after_quality('S4:3'), PEEK5)
GROUPS['meta5']['m75-p-list'] = ('G', 'm75-geometry', ['R:100', OK, 'R:50', D, D, OK, 'R:50'] + [D, 'R:20'] * 18 + [BACK, 'R:30', BACK, 'R:30'] + ['PEEK:0xc9671c:4'])
for _n in GROUPS['meta5']:
    PLANS[_n] = NATIVE5
CARDS['m75-p-fx'] = fxsets(_fx, 1)
ARGS['m75-p-fbkt'] = ' --face-results empty'

# Effects in the cropped frame (X100T_M75_PHOTOGRAPHIC_COMPATIBILITY.md): each effect at stock 3:2 and at L 65:24 from
# the card's settings file (aspect word 0 / 1), on a scene that shows it: m70-tone (bright ramps and saturated patches)
# for halation, Color Chrome, light leaks, borders, the stamp, NEGATIVE and half-step tone; m70-detail for grain and
# CLARITY. MONOCHROMATIC COLOR needs a monochrome film and is not in this set.
EFFECT_SETS = {
    'grain': ('m70-detail', {0: 2, 1: 1}),
    'halation': ('m70-tone', {2: 2, 3: 0, 6: 2}),
    'chrome': ('m70-tone', {4: 2, 5: 2}),
    'clarity': ('m70-detail', {7: 5}),
    'leaks': ('m70-tone', {8: 1, 9: 1, 10: 1}),
    'borders': ('m70-tone', {11: 1, 12: 2}),
    'stamp': ('m70-tone', {13: 1}),
    'negative': ('m70-tone', {17: 1}),
    'tone': ('m70-tone', {20: 4, 21: 1}),
    'none': ('m70-tone', {}),
}
GROUPS['fx5'] = {}
for _e, (_scene, _values) in EFFECT_SETS.items():
    for _tag, _aspect in (('3x2', 0), ('6524', 1)):
        _n = f'm75-e-{_e}-{_tag}'
        _st, _sc, _steps = capture('G', [], PEEK5)
        GROUPS['fx5'][_n] = (_st, _scene, _steps)
        PLANS[_n] = NATIVE5
        CARDS[_n] = fxsets(_values, _aspect)

# The 18-choice matrix: the stock M and S 16:9 and 1:1 choices encoded on plan-size5, through the native list.
GROUPS['stock4'] = {f'm75-s-{_l.replace(":", "x")}': capture('G', nsize(_l), PEEK5) for _l in ('M16:9', 'M1:1', 'S16:9', 'S1:1')}
for _n in GROUPS['stock4']:
    PLANS[_n] = NATIVE5

# m75-e-negative-3x2 saved before its capture finished (status 'running', no scanout at SAVE; kept as recorded):
# NEGATIVE's extra full-frame pass outlasts SHOT's wait. Both NEGATIVE runs again with 600 M more instructions first.
GROUPS['fxneg'] = {}
for _tag, _aspect in (('3x2', 0), ('6524', 1)):
    _n = f'm75-e2-negative-{_tag}'
    _st, _sc, _steps = capture('G', [], PEEK5)
    _i = _steps.index('SAVE')
    GROUPS['fxneg'][_n] = (_st, 'm70-tone', _steps[:_i] + ['R:600'] + _steps[_i:])
    PLANS[_n] = NATIVE5
    CARDS[_n] = fxsets({17: 1}, _aspect)

# Effects that need their own conditions (fx5 left them unmeasurable, kept as recorded): HALATION needs highlights over
# its 244 threshold (m75-e-none-3x2 peaks at 148 at 1/500 f/8), so it and its no-effect twin run at 1/60 f/8 and 1/60
# f/4; half-step tone is selected through SHOOTING MENU 2 as M72-M74 did (m72.hl, +1.5), not by the card file alone;
# grain and CLARITY get a no-effect twin on their own scene (m70-detail).
from m72_tools import runs as m72  # noqa: E402
GROUPS['fx6'] = {}
for _tag, _aspect in (('3x2', 0), ('6524', 1)):
    for _ex, _ap in (('60f8', '8'), ('60f4', '4')):
        for _e, _values in (('halation', {2: 2, 3: 0, 6: 2}), ('none', {})):
            _n = f'm75-e3-{_e}-{_ex}-{_tag}'
            _st, _sc, _steps = capture('G', [], PEEK5)
            _steps = [x for x in _steps if x not in M500]
            GROUPS['fx6'][_n] = (_st, 'm70-tone', ['S:shutter_speed_dial:60', f'S:aperture_ring:{_ap}'] + _steps)
            CARDS[_n] = fxsets(_values, _aspect)
    _st, _sc, _steps = capture('G', m72.hl(1.5), PEEK5)
    GROUPS['fx6'][f'm75-e3-tone-{_tag}'] = (_st, 'm70-tone', _steps)
    CARDS[f'm75-e3-tone-{_tag}'] = fxsets({}, _aspect)
    _st, _sc, _steps = capture('G', [], PEEK5)
    GROUPS['fx6'][f'm75-e3-none-detail-{_tag}'] = (_st, 'm70-detail', _steps)
    CARDS[f'm75-e3-none-detail-{_tag}'] = fxsets({}, _aspect)
for _n in GROUPS['fx6']:
    PLANS[_n] = NATIVE5

# JPEG quality in the crop (X100T_M75_PHOTOGRAPHIC_COMPATIBILITY.md): NORMAL, ULTRAFINE, ULTRAFINE+RAW and RAW at
# L 65:24 (IMAGE QUALITY rows 1, 5, 6, 4; IMAGE SIZE then from the reopened menu), each against its stock 3:2 twin.
GROUPS['qual'] = {}
for _q, _row in (('normal', 1), ('ultra', 5), ('ultraraw', 6), ('raw', 4)):
    GROUPS['qual'][f'm75-q-{_q}-3x2'] = capture('G', quality(_row), PEEK5)
    GROUPS['qual'][f'm75-q-{_q}-6524'] = capture('G', quality(_row) + size_after_quality('L65:24'), PEEK5)
for _n in GROUPS['qual']:
    PLANS[_n] = NATIVE5

# HALATION at STRENGTH ULTRA (4) and SIZE 2 at 1/60 f/8 (no-effect twins: m75-e3-none-60f8-*); MONOCHROMATIC COLOR
# (WC +5, MG -3) on stock MONOCHROME (plan-f picker position 15), each with its MONOCHROME no-effect twin.
GROUPS['fx7'] = {}
for _tag, _aspect in (('3x2', 0), ('6524', 1)):
    _st, _sc, _steps = capture('G', [], PEEK5)
    _steps = [x for x in _steps if x not in M500]
    GROUPS['fx7'][f'm75-e4-halultra-{_tag}'] = (_st, 'm70-tone', ['S:shutter_speed_dial:60', 'S:aperture_ring:8'] + _steps)
    CARDS[f'm75-e4-halultra-{_tag}'] = fxsets({2: 4, 3: 0, 6: 2}, _aspect)
    for _e, _values in (('mono', {18: 5, 19: 12}), ('mononone', {})):
        _st, _sc, _steps = capture('G', m74.pick_film(15), PEEK5)
        GROUPS['fx7'][f'm75-e4-{_e}-{_tag}'] = (_st, 'm70-tone', _steps)
        CARDS[f'm75-e4-{_e}-{_tag}'] = fxsets(_values, _aspect)
for _n in GROUPS['fx7']:
    PLANS[_n] = NATIVE5

# m75-q-raw-6524 (kept, failed harness run): with RAW only stock skips IMAGE SIZE, so size_after_quality's U landed on
# ISO and its downs set ISO 400 (RAF Exif); the ratio word stayed 0. Corrected order: L 65:24 first, then RAW (IMAGE
# QUALITY is one row below the reopened IMAGE SIZE), and the list as it stands with RAW selected.
_RAW_AFTER = [OK, 'R:50', D, OK, 'R:50'] + [D] * 4 + [OK, 'R:50', BACK, 'R:50']
GROUPS['qual2'] = {'m75-q2-raw-6524': capture('G', nsize('L65:24') + _RAW_AFTER, PEEK5),
                   'm75-q2-raw-menu': ('G', 'm75-geometry', ['R:100'] + nsize('L65:24') + _RAW_AFTER + [OK, 'R:50', 'R:30', D, 'R:30', D, 'R:30', OK, 'R:50', BACK, 'R:30', BACK, 'R:30'] + PEEK5)}
for _n in GROUPS['qual2']:
    PLANS[_n] = NATIVE5

# Q menu (X100T_M75_HANDOFF.md, Q/Fn): IMAGE SIZE is Q's row 2, column 2 (Q opens on SELECT CUSTOM SETTING; M73's Q
# helpers). The command dial walks the value list one detent at a time in each direction from L 3:2; screenshots per detent.
_QOPEN, _QEXIT = ['P:quick_menu_button', 'R:60'], ['P:quick_menu_button', 'R:60']
_QSIZE = [D, 'R:20', 'P:selector.right::4', 'R:20']
GROUPS['qfn'] = {
    'm75-qn-left': ('G', 'm75-geometry', ['R:100'] + _QOPEN + _QSIZE + ['ROT:command_dial:-1', 'R:30'] * 20 + _QEXIT + PEEK5),
    'm75-qn-right': ('G', 'm75-geometry', ['R:100'] + _QOPEN + _QSIZE + ['ROT:command_dial:1', 'R:30'] * 20 + _QEXIT + PEEK5),
}
for _n in GROUPS['qfn']:
    PLANS[_n] = NATIVE5

# Q with an added ratio active (m75-qn-left/right: Q cycles the nine stock choices only): L 65:24 from the menu, then
# Q opened on IMAGE SIZE and left untouched (ratio kept), or turned one detent (a stock choice: ratio cleared).
GROUPS['qfn2'] = {
    'm75-qn-keep': capture('G', nsize('L65:24') + _QOPEN + _QSIZE + ['R:30'] + _QEXIT, PEEK5),
    'm75-qn-turn': capture('G', nsize('L65:24') + _QOPEN + _QSIZE + ['ROT:command_dial:1', 'R:30'] + _QEXIT, PEEK5),
}
for _n in GROUPS['qfn2']:
    PLANS[_n] = NATIVE5

# CONTINUOUS on plan-size5 (plan-size2's m75-c runs predate the metadata rule): L 65:24, DRIVE CONTINUOUS (row 1, as
# M74's burst runs), a held full press, then the Exif of every frame.
GROUPS['cont5'] = {'m75-p-cl': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + nsize('L65:24') + m74.drive(1) +
                                ['R:100'] + PEEK5 + ['P:shutter_button:full:50', 'R:300', 'SAVE'] + PEEK5)}
PLANS['m75-p-cl'] = NATIVE5
ARGS['m75-p-cl'] = m74.FACE


def setup(qual, group):
    qual = Path(qual)
    qual.mkdir(parents=True, exist_ok=True)
    (qual / 'run-one.sh').write_bytes(RUN_ONE)
    (qual / 'batch.sh').write_bytes(m70.BATCH.format(qual=qual.name).encode())
    for name, (stage, scene, steps) in GROUPS[group].items():
        source = SCENES / f'{scene}.bmp' if (SCENES / f'{scene}.bmp').exists() else m70.SCENES / f'{scene}.bmp'
        target = qual / f'scene-{name}.bmp'
        if target.exists():
            target.unlink()
        try:
            os.link(source, target)
        except OSError:
            shutil.copyfile(source, target)
        (qual / f'{name}-stage.txt').write_bytes(stage.encode() + b'\n')
        extra = ARGS.get(name, '')
        if name in CARDS:
            card = qual / f'{name}-FXSETS.BIN'
            card.write_bytes(CARDS[name])
            extra += f' --card-file FUJIMOD/FXSETS.BIN={card.as_posix()}'
        (qual / f'{name}-args.txt').write_bytes(f'--sensor-scene m60/{qual.name}/scene-{name}.bmp{extra}\n'.encode())
        (qual / f'{name}-steps.txt').write_bytes((' '.join(steps) + '\n').encode())
        if name in PLANS:
            (qual / f'{name}-plan.txt').write_bytes(PLANS[name].encode() + b'\n')
    (qual / f'{group}.txt').write_bytes(('\n'.join(GROUPS[group]) + '\n').encode())
    print(len(GROUPS[group]), 'runs in', qual)


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])

