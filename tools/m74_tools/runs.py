# SPDX-License-Identifier: GPL-2.0-or-later
"""M74: experimental-emulator runs (X100T_M74_*.md).

    python reports/m74_tools/runs.py setup QUAL_DIR GROUP [PLAN]

PLAN is relative to reports/ (default m73-prov/plan-f, the M73 final plan). Scenes, exposure and menu helpers are M70's,
tone helpers M72's, Q and recipe helpers M73's. POWER_CYCLE turns the ON/OFF switch off and lets stock's own power-off
sequence run until the supply goes off (each S step runs 60 M instructions and records a supply off instead of raising),
then PO powers on from the same board with its NAND and card, replaying the boot install for stage G."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m70_tools import runs as m70  # noqa: E402
from m70_tools.runs import M125, M500, D, OK, BACK, tab2  # noqa: E402
from m71_tools.runs import BW  # noqa: E402
from m72_tools import runs as m72  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
RUN_ONE = (Path(__file__).parent / 'run-one.sh.in').read_bytes()
PLAN_F = 'm73-prov/plan-f'
_SYM = json.loads((DEV / 'reports' / PLAN_F / 'plan.json').read_text())['symbols']
VALUES, TONE = _SYM['x100t_fx_values'] + 4 * 20, _SYM['x100t_fx_tone']
MOD = [f'PEEK:{VALUES:#x}:8', f'PEEK:{TONE:#x}:32']
FIELDS = m70.FIELDS
POWER_OFF = ['S:power_switch:OFF'] * 24
POWER_CYCLE = POWER_OFF + ['PO', 'R:300']


def shot(stage, scene, settings, exposure=M500, between=(), after=()):
    """Settings, peeks, then whatever `between` does (a power cycle), peeks again, a watched shot and the card."""
    steps = (['R:100'] + list(exposure) + list(settings) + FIELDS + MOD + list(between) + FIELDS + MOD +
             ['R:100', BW, 'SHOT', 'R:100', 'BWE', 'SAVE'] + list(after) + MOD)
    return stage, scene, steps


GROUPS = {}
GROUPS['persist'] = {
    'm74-p-a-hl+1': shot('A', 'm70-tone', m72.stock_tab2(3, 1), between=POWER_CYCLE),
    'm74-p-g-hl+1.5': shot('G', 'm70-tone', m72.hl(1.5), between=POWER_CYCLE),
    'm74-p-g-sh-0.5': shot('G', 'm70-tone', m72.sh(-0.5), exposure=M125, between=POWER_CYCLE),
}
GROUPS['explore'] = {'m74-x-tabs': ('G', 'm70-tone', ['R:100', OK, 'R:50', 'P:selector.left::4'] + [D, 'R:20'] * 9)}
TAB3 = [OK, 'R:50', 'P:selector.left::4', D, D, 'P:selector.right::4']
GROUPS['explore2'] = {
    'm74-x-editsave': ('G', 'm70-tone', ['R:100'] + m72.hl(1.5) + TAB3 + [D, D, OK, 'R:50', OK, 'R:50', OK, 'R:50', 'P:selector.up::4', 'R:30', OK, 'R:60', BACK, 'R:30', BACK, 'R:30', BACK, 'R:30'] + FIELDS + MOD),
    'm74-x-bkt': ('G', 'm70-tone', ['R:100', OK, 'R:50'] + [D] * 6 + [OK, 'R:50', OK, 'R:50', OK, 'R:50', D, 'R:30', OK, 'R:50', BACK, 'R:30', BACK, 'R:30']),
}
BKT = [OK, 'R:50'] + [D] * 6 + [OK, 'R:50']            # SHOOTING MENU 1 row 6, from a menu opened on its first row
GROUPS['explore3'] = {
    'm74-x-bkt-list': ('G', 'm70-tone', ['R:100'] + BKT + [OK, 'R:50'] + [D, 'R:10'] * 24),
    'm74-x-bkt-list-a': ('A', 'm70-tone', ['R:100'] + BKT + [OK, 'R:50'] + [D, 'R:10'] * 24),
}
GROUPS['explore4'] = {'m74-x-drive': ('G', 'm70-tone', ['R:100', 'P:drive_button', 'R:50'] + [D, 'R:20'] * 8 + ['P:selector.right::4', 'R:20', 'P:selector.left::4', 'R:20', BACK, 'R:30'])}
# Multi-frame qualification (X100T_M74_MULTIFRAME_CAPTURE.md, X100T_M74_FILM_BRACKETING.md). Manual focus throughout: in
# AF-S a single full press starts focusing and the lens is still moving when the sensor latches its focus, so a guest
# timing change alone alters the RAW (X100T_M74_RAW_INTEGRITY.md). DRIVE rows (m74-x-drive): 0 STILL IMAGE, 1 CONTINUOUS
# (LOW / HIGH by LEFT / RIGHT), 2 AE BKT, 3 ISO BKT, 4 FILM SIMULATION BKT, 5 WB BKT, 6 DR BKT, 7 MULTIPLE EXPOSURE,
# 8 MOTION PANORAMA. Plan-f film order in every picker (m74-x-bkt-list): stock 0-5, then ETERNA 6, CLASSIC Neg. 7,
# ETERNA BLEACH BYPASS 8, NOSTALGIC Neg. 9, REALA ACE 10, ACROS 11-14, MONOCHROME 15-18, SEPIA 19 (stock: 0-5 then
# MONOCHROME 6-9, SEPIA 10).
MF = ['S:focus_mode_selector:M']
PROBE = [f'DEV:{k}' for k in ('i2c-motor-bridge', 'X70SensorCaptureDMA', 'x70-sensor-capture-dma', 'sensor-capture-dma',
                               'exr2-sensor-capture-dma', 'exr2-isp-input', 'exr2-isp-raw-conversion', 'exr2-image-transfer')]
PLANF_ORDER = ['provia', 'velvia', 'astia', 'chrome', 'neghi', 'negstd', 'eterna', 'classicneg', 'bleach', 'nostalgic', 'reala',
               'acros', 'acros-ye', 'acros-r', 'acros-g', 'mono', 'mono-ye', 'mono-r', 'mono-g', 'sepia']


def drive(row, right=0):
    return ['P:drive_button', 'R:50'] + [D] * row + (['P:selector.right::4'] * right) + [OK, 'R:100']


def pick_film(position):
    """SHOOTING MENU 1 row 5, from a menu opened on its first row (no earlier menu change in the run)."""
    return [OK, 'R:50'] + [D] * 5 + [OK, 'R:50'] + [D] * position + [OK, 'R:50', BACK, 'R:50']


def bracket_films(f2, f3, f1=None):
    """FILM SIMULATION BKT: FILM 1 / 2 / 3 to plan-f picker positions (defaults PROVIA, Velvia, ASTIA), each from its
    current value, from a menu opened on SHOOTING MENU 1's first row."""
    out = [OK, 'R:50'] + [D] * 6 + [OK, 'R:50']
    for row, (now, want) in enumerate(((0, f1), (1, f2), (2, f3))):
        if want is None:
            continue
        out += ([D] * row) + [OK, 'R:50'] + ([D] * (want - now) if want >= now else ['P:selector.up::4'] * (now - want)) + [OK, 'R:50']
        out += ['P:selector.up::4'] * row
    return out + [BACK, 'R:50', BACK, 'R:50']


def capture(stage, settings, burst, jpegs, plan=None):
    steps = ['R:100'] + MF + list(M500) + list(settings) + FIELDS + MOD + burst + [f'UNTILJPG:{jpegs}:3000'] + PROBE + ['SAVE'] + MOD
    return stage, 'm70-tone', steps


SHOOT = ['SHOT']
HOLD = ['P:shutter_button:full:200', 'R:300']
GROUPS['drive'] = {
    'm74-d-a-single': capture('A', [], SHOOT, 1),
    'm74-d-g-single': capture('G', [], SHOOT, 1),
    'm74-d-a-cl': capture('A', drive(1), HOLD, 2),
    'm74-d-g-cl': capture('G', drive(1), HOLD, 2),
    'm74-d-a-ch': capture('A', drive(1, right=1), HOLD, 2),
    'm74-d-g-ch': capture('G', drive(1, right=1), HOLD, 2),
    'm74-d-a-fbkt': capture('A', drive(4), SHOOT, 3),
    'm74-d-g-fbkt': capture('G', drive(4), SHOOT, 3),
    'm74-d-g-fbkt-eterna-acros': capture('G', bracket_films(6, 11) + drive(4), SHOOT, 3),
    'm74-d-g-ref-eterna': capture('G', pick_film(6), SHOOT, 1),
    'm74-d-g-ref-acros': capture('G', pick_film(11), SHOOT, 1),
    'm74-d-a-ref-velvia': capture('A', pick_film(1), SHOOT, 1),
    'm74-d-a-ref-astia': capture('A', pick_film(2), SHOOT, 1),
}
# After m72.hl / m72.sh the menu reopens on SHOOTING MENU 2; from there one D in the tab column reaches SHOOTING MENU 3
# (row 1 SELECT CUSTOM SETTING, row 2 EDIT/SAVE CUSTOM SETTING, m74-x-tabs).
TAB3_FROM2 = [OK, 'R:50', 'P:selector.left::4', D, 'P:selector.right::4', 'R:30']
GROUPS['explore5'] = {'m74-x-editsave2': ('G', 'm70-tone', ['R:100'] + m72.hl(1.5) + TAB3_FROM2 + [D, D, OK, 'R:50', OK, 'R:50', D, 'R:20', OK, 'R:50', D, 'R:20', D, 'R:20', OK, 'R:60', BACK, 'R:30', BACK, 'R:30'])}
# Persistence with manual focus and same-run controls (the pilot above photographed a flat field after PO before the
# runner correction, and used AF-S, see X100T_M74_RAW_INTEGRITY.md). Each cycled run has an uncycled twin.
def pshot(stage, settings, cycle, after_cycle=(), exposure=M500):
    steps = (['R:100'] + MF + list(exposure) + list(settings) + FIELDS + MOD + (POWER_CYCLE + MF if cycle else []) +
             list(after_cycle) + FIELDS + MOD + ['R:100', 'SHOT', 'R:100', 'SAVE'] + MOD)
    return stage, 'm70-tone', steps


GROUPS['persist2'] = {}
for _name, _stage, _set, _exp in (('a-hl+1', 'A', m72.stock_tab2(3, 1), M500), ('g-hl+1.5', 'G', m72.hl(1.5), M500),
                                  ('g-sh-0.5', 'G', m72.sh(-0.5), M125), ('g-hl+2', 'G', m72.hl(2), M500)):
    GROUPS['persist2'][f'm74-p2-{_name}-nocycle'] = pshot(_stage, _set, False, exposure=_exp)
    if _name != 'g-hl+2':
        GROUPS['persist2'][f'm74-p2-{_name}'] = pshot(_stage, _set, True, exposure=_exp)
# Ownership: after the restore, one HIGHLIGHT step up from the restored +1.5 through the native menu must give +2.
GROUPS['persist2']['m74-p2-g-hl+1.5-up'] = pshot('G', m72.hl(1.5), True, after_cycle=m72.tab2(3, 1))
# SHOOTING MENU 3 is entered on row 0 (WHITE BALANCE). EDIT/SAVE CUSTOM SETTING (row 2) lists CUSTOM 1-7; each opens
# a page whose first row is SAVE CURRENT SETTINGS (m74-x-editsave2).
def save_custom(slot):
    return [D, D, OK, 'R:50'] + [D] * (slot - 1) + [OK, 'R:50', OK, 'R:60']


GROUPS['explore6'] = {'m74-x-save-c2': ('G', 'm70-tone', ['R:100'] + m72.hl(1.5) + TAB3_FROM2 + save_custom(2) +
                                        [OK, 'R:60', BACK, 'R:40', BACK, 'R:40', BACK, 'R:40', BACK, 'R:40', OK, 'R:60', BACK, 'R:40'])}
U = 'P:selector.up::4'
CONFIRM = [U, OK, 'R:60']                      # the SAVE CUSTOM SETTING dialog opens on CANCEL (m74-x-save-c2)
SAVE_EXIT = [BACK, 'R:40', BACK, 'R:40', BACK, 'R:40']


def select_custom(slot, at_row=2):
    """SELECT CUSTOM SETTING (SHOOTING MENU 3 row 1) from a menu that reopens on SHOOTING MENU 3 row `at_row`."""
    return [OK, 'R:50'] + [U] * (at_row - 1) + [OK, 'R:50'] + [D] * (slot - 1) + [OK, 'R:60']


GROUPS['explore7'] = {'m74-x-select-c2': ('G', 'm70-tone', ['R:100'] + m72.hl(1.5) + TAB3_FROM2 + save_custom(2) + CONFIRM +
                                          SAVE_EXIT + select_custom(2) + ['R:60', OK, 'R:60', BACK, 'R:40', BACK, 'R:40'] + FIELDS + MOD)}
# Film BKT with the emulator's declared empty face results (m74-d-*-fbkt stalled in stock and plan-f without them: the
# bracket's completion waits on face detection, X100T_BRACKET_REPORT.md). Latency is the model's 223,200 ticks, measured
# on X-E2S, not X100T. Every reference single shot uses the same option.
ARGS = {}
FACE = ' --face-results empty'
GROUPS['fbkt'] = {
    'm74-f-a-fbkt': capture('A', drive(4), SHOOT, 3),
    'm74-f-g-fbkt': capture('G', drive(4), SHOOT, 3),
    'm74-f-g-fbkt-eterna-acros': capture('G', bracket_films(6, 11) + drive(4), SHOOT, 3),
    'm74-f-g-fbkt-classicneg-reala-bleach': capture('G', bracket_films(8, 10, f1=7) + drive(4), SHOOT, 3),
    'm74-f-a-provia': capture('A', [], SHOOT, 1),
    'm74-f-g-provia': capture('G', [], SHOOT, 1),
    'm74-f-a-velvia': capture('A', pick_film(1), SHOOT, 1),
    'm74-f-a-astia': capture('A', pick_film(2), SHOOT, 1),
    'm74-f-g-eterna': capture('G', pick_film(6), SHOOT, 1),
    'm74-f-g-acros': capture('G', pick_film(11), SHOOT, 1),
    'm74-f-g-classicneg': capture('G', pick_film(7), SHOOT, 1),
    'm74-f-g-bleach': capture('G', pick_film(8), SHOOT, 1),
    'm74-f-g-reala': capture('G', pick_film(10), SHOOT, 1),
    'm74-f-a-single-noface': capture('A', [], SHOOT, 1),
}
for _n in GROUPS['fbkt']:
    if not _n.endswith('noface'):
        ARGS[_n] = FACE
# C1-C7 with half steps (X100T_M74_TONE_PERSISTENCE.md). m74-x-select-c2 showed the SAVE CURRENT SETTINGS row needs a
# settled page before OK opens the SAVE CUSTOM SETTING dialog (opens on CANCEL), so the waits here are longer.
def save_custom_settled(slot):
    return [D, D, OK, 'R:100'] + [D] * (slot - 1) + [OK, 'R:150', OK, 'R:150', U, 'R:30', OK, 'R:120', BACK, 'R:60', BACK, 'R:60', BACK, 'R:60']


def tab2_from3(row, n, at=2):
    """SHOOTING MENU 2 row `row` from a menu that reopens on SHOOTING MENU 3 row `at`."""
    way = 'up' if n > 0 else 'down'
    return ([OK, 'R:50', 'P:selector.left::4', U, 'P:selector.right::4', 'R:30'] + [D] * row + [OK, 'R:50'] +
            [f'P:selector.{way}::4'] * abs(n) + ['R:50', OK, 'R:50', BACK, 'R:50'])


def select_from2(slot):
    """SELECT CUSTOM SETTING from a menu that reopens on SHOOTING MENU 2."""
    return [OK, 'R:50', 'P:selector.left::4', D, 'P:selector.right::4', 'R:30', D, OK, 'R:100'] + [D] * (slot - 1) + [OK, 'R:150']


SHOT_SAVE = ['R:100', 'SHOT', 'R:100', 'SAVE']
GROUPS['custom'] = {
    # +1.5 saved to CUSTOM 2; HIGHLIGHT then moved to +2 and photographed; CUSTOM 2 selected and photographed; power
    # cycle and photographed again. Each photograph has an uncycled single-setting twin in persist2.
    'm74-c-c2': ('G', 'm70-tone', ['R:100'] + MF + list(M500) + m72.hl(1.5) + TAB3_FROM2 + save_custom_settled(2) +
                 FIELDS + MOD + tab2_from3(3, 1) + FIELDS + MOD + SHOT_SAVE + select_from2(2) + ['R:60', BACK, 'R:60', BACK, 'R:60'] +
                 FIELDS + MOD + SHOT_SAVE + POWER_CYCLE + MF + FIELDS + MOD + SHOT_SAVE + MOD),
    # CUSTOM 7 never saved, selected while HIGHLIGHT is +1.5: the slot's stock default.
    'm74-c-c7-unsaved': ('G', 'm70-tone', ['R:100'] + MF + list(M500) + m72.hl(1.5) + select_from2(7) + ['R:60', BACK, 'R:60', BACK, 'R:60'] +
                         FIELDS + MOD + SHOT_SAVE + MOD),
    'm74-c-hl0-nocycle': pshot('G', [], False),
}
# Burst rate: shorter held presses (millions of instructions), stock and plan-f. m74-d-*-cl / -ch held 200 M and saved
# 16-17 frames in both modes, so the frame count there may be a burst limit rather than a rate.
GROUPS['rate'] = {f'm74-r-{st.lower()}-{m}-{h}': capture(st, drive(1, right=int(m == 'ch')), [f'P:shutter_button:full:{h}', 'R:300'], 1)
                  for st in ('A', 'G') for m in ('cl', 'ch') for h in (20, 50)}
FX_PAGE = [OK, 'R:50', 'P:selector.left::4'] + [D] * 5 + ['P:selector.right::4', 'R:30', OK, 'R:80']  # SHOOTING MENU 6 row 0
GROUPS['explore8'] = {'m74-x-effects': ('G', 'm70-tone', ['R:100'] + FX_PAGE + [D, 'R:20'] * 10 + [OK, 'R:60'] + [D, 'R:20'] * 3 + [BACK, 'R:40'])}
# m74-c-c2 (kept, failed harness attempt): presses 4 M instructions apart outran the custom-setting pages; the SAVE dialog
# opened a press late, so UP and OK reached CUSTOM RESET and later presses changed rows on the CUSTOM 2 page. Here every
# press is followed by a settle, and the run is split at the points where each state is photographed.
def slow(keys, settle='R:80'):
    out = []
    for key in keys:
        out.append(key)
        if key.startswith('P:'):
            out.append(settle)
    return out


SAVE_C = lambda slot: slow([OK, 'P:selector.left::4', D, 'P:selector.right::4', D, D, OK] + [D] * (slot - 1) +
                           [OK, OK, U, OK, BACK, BACK, BACK], 'R:150')
SELECT_C = lambda slot, back_tabs: slow([OK, 'P:selector.left::4'] + back_tabs + ['P:selector.right::4', D, OK] + [D] * (slot - 1) +
                                        [OK, BACK, BACK], 'R:150')
GROUPS['custom2'] = {
    # Save +1.5 to CUSTOM 2, photograph (+1.5); then reset HIGHLIGHT to 0 through SHOOTING MENU 2 and photograph (0);
    # then select CUSTOM 2 and photograph (+1.5); then cycle power and photograph (+1.5).
    'm74-c2-c2': ('G', 'm70-tone', ['R:100'] + MF + list(M500) + m72.hl(1.5) + SAVE_C(2) + FIELDS + MOD + SHOT_SAVE +
                  slow([OK, 'P:selector.left::4', U, 'P:selector.right::4', D, D, D, OK] + [D] * 3 + [OK, BACK], 'R:150') +
                  FIELDS + MOD + SHOT_SAVE + SELECT_C(2, [D]) + FIELDS + MOD + SHOT_SAVE + POWER_CYCLE + MF + FIELDS + MOD + SHOT_SAVE + MOD),
}
# Burst compatibility (X100T_M74_BURST_EFFECTS.md). FILM EFFECTS rows (m74-x-effects): 0 GRAIN EFFECT page, 1 HALATION
# EFFECT page, 2 COLOR CHROME EFFECT, (film and bracket choices come first: FX_PAGE reaches SHOOTING MENU 6 from
# SHOOTING MENU 1, where those leave the menu) 3 COLOR CHROME FX BLUE, 4 CLARITY, 5 LIGHT LEAKS page; popups open on the current value.
CHROME_STRONG_BLUE_WEAK = slow(FX_PAGE + [D, D, OK, D, D, OK, D, OK, D, OK, BACK, BACK], 'R:100')
GROUPS['burstfx'] = {
    'm74-b-g-chrome': capture('G', CHROME_STRONG_BLUE_WEAK, SHOOT, 1),
    'm74-b-g-cl-chrome': capture('G', CHROME_STRONG_BLUE_WEAK + drive(1), ['P:shutter_button:full:50', 'R:300'], 2),
    'm74-b-g-ch-hl+1.5': capture('G', m72.hl(1.5) + drive(1, right=1), ['P:shutter_button:full:50', 'R:300'], 2),
    'm74-b-g-hl+1.5': capture('G', m72.hl(1.5), SHOOT, 1),
    'm74-b-g-fbkt-hl+1.5': capture('G', bracket_films(6, 11) + drive(4) + m72.hl(1.5), SHOOT, 3),
    'm74-b-g-eterna-hl+1.5': capture('G', pick_film(6) + m72.hl(1.5), SHOOT, 1),
    'm74-b-g-acros-hl+1.5': capture('G', pick_film(11) + tab2(2, 3), SHOOT, 1),
    'm74-b-g-fbkt-chrome': capture('G', bracket_films(6, 11) + CHROME_STRONG_BLUE_WEAK + drive(4), SHOOT, 3),
    'm74-b-g-eterna-chrome': capture('G', pick_film(6) + CHROME_STRONG_BLUE_WEAK, SHOOT, 1),
    'm74-b-g-acros-chrome': capture('G', pick_film(11) + CHROME_STRONG_BLUE_WEAK, SHOOT, 1),
}
for _n in GROUPS['burstfx']:
    ARGS[_n] = FACE
# Every remaining plan-f picker film in a bracket, three per run, each against its own single shot.
REST = [(3, 4, 5), (9, 12, 13), (14, 15, 16), (17, 18, 19)]
GROUPS['fbkt2'] = {}
for _a, _b, _c in REST:
    GROUPS['fbkt2'][f'm74-f2-fbkt-{PLANF_ORDER[_a]}-{PLANF_ORDER[_b]}-{PLANF_ORDER[_c]}'] = capture('G', bracket_films(_b, _c, f1=_a) + drive(4), SHOOT, 3)
    for _f in (_a, _b, _c):
        GROUPS['fbkt2'][f'm74-f2-{PLANF_ORDER[_f]}'] = capture('G', pick_film(_f), SHOOT, 1)
for _n in GROUPS['fbkt2']:
    ARGS[_n] = FACE
# m74-c2-c2 (kept, failed harness attempt): with 150 M settles the SAVE CUSTOM SETTING dialog still opened only after
# later presses had moved the page cursor to RESET; CUSTOM 2 was not saved (photographs 3 and 4 equal HIGHLIGHT 0).
SAVE_C_LONG = lambda slot: (slow([OK, 'P:selector.left::4', D, 'P:selector.right::4', D, D, OK] + [D] * (slot - 1) + [OK], 'R:150') +
                            [OK, 'R:600', 'R:600', U, 'R:300', OK, 'R:600', 'R:600'] + slow([BACK, BACK, BACK], 'R:300'))
GROUPS['custom3'] = {
    'm74-c3-c2': ('G', 'm70-tone', ['R:100'] + MF + list(M500) + m72.hl(1.5) + SAVE_C_LONG(2) + FIELDS + MOD + SHOT_SAVE +
                  slow([OK, 'P:selector.left::4', U, 'P:selector.right::4', D, D, D, OK] + [D] * 3 + [OK, BACK], 'R:150') +
                  FIELDS + MOD + SHOT_SAVE + SELECT_C(2, [D]) + ['R:600'] + FIELDS + MOD + SHOT_SAVE + POWER_CYCLE + MF + FIELDS + MOD + SHOT_SAVE + MOD),
}
# m74-b-g-acros-hl+1.5 (kept, failed harness reference): ACROS is an added film and keeps COLOR selectable in SHOOTING
# MENU 2 (only stock's MONOCHROME films dim it), so tab2(2, 3) set SHARPNESS to -2 instead of HIGHLIGHT.
GROUPS['acrosref'] = {'m74-b-g-acros-hl+1.5b': capture('G', pick_film(11) + m72.hl(1.5), SHOOT, 1)}
ARGS['m74-b-g-acros-hl+1.5b'] = FACE
# m74-c3-c2 (kept, failed harness attempt): even after 1.2 G instructions the dialog had not opened; it appears after a
# BACK from the slot page, as M55's save() (reports/m55_tools) already did: OK on SAVE CURRENT SETTINGS, BACK, UP to OK,
# OK. The earlier UP moved the page cursor to RESET.
SAVE_C_BACK = lambda slot: (slow([OK, 'P:selector.left::4', D, 'P:selector.right::4', D, D, OK] + [D] * (slot - 1) + [OK], 'R:150') +
                            slow([OK, BACK, U, OK], 'R:300') + slow([BACK, BACK, BACK], 'R:300'))
GROUPS['custom4'] = {
    'm74-c4-c2': ('G', 'm70-tone', ['R:100'] + MF + list(M500) + m72.hl(1.5) + SAVE_C_BACK(2) + FIELDS + MOD + SHOT_SAVE +
                  slow([OK, 'P:selector.left::4', U, 'P:selector.right::4', D, D, D, OK] + [D] * 3 + [OK, BACK], 'R:150') +
                  FIELDS + MOD + SHOT_SAVE + SELECT_C(2, [D]) + ['R:600'] + FIELDS + MOD + SHOT_SAVE + POWER_CYCLE + MF + FIELDS + MOD + SHOT_SAVE + MOD),
}
# Bracket slots and drive mode across a power cycle: ETERNA / ACROS chosen, cycled, then one press.
GROUPS['fbktcycle'] = {'m74-f3-fbkt-eterna-acros-cycle': capture('G', bracket_films(6, 11) + drive(4) + POWER_CYCLE + MF, SHOOT, 3)}
ARGS['m74-f3-fbkt-eterna-acros-cycle'] = FACE
PLANS = {}


def setup(qual, group, plan=None):
    qual = Path(qual)
    qual.mkdir(parents=True, exist_ok=True)
    (qual / 'run-one.sh').write_bytes(RUN_ONE)
    (qual / 'batch.sh').write_bytes(m70.BATCH.format(qual=qual.name).encode())
    for name, (stage, scene, steps) in GROUPS[group].items():
        shutil.copyfile(m70.SCENES / f'{scene}.bmp', qual / f'scene-{name}.bmp')
        (qual / f'{name}-stage.txt').write_bytes(stage.encode() + b'\n')
        (qual / f'{name}-args.txt').write_bytes(f'--sensor-scene m60/{qual.name}/scene-{name}.bmp{ARGS.get(name, "")}\n'.encode())
        (qual / f'{name}-steps.txt').write_bytes((' '.join(steps) + '\n').encode())
        p = plan or PLANS.get(name)
        if p:
            (qual / f'{name}-plan.txt').write_bytes(p.encode() + b'\n')
    (qual / f'{group}.txt').write_bytes(('\n'.join(GROUPS[group]) + '\n').encode())
    print(len(GROUPS[group]), 'runs in', qual)


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
