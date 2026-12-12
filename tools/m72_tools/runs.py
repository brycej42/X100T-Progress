# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: experimental-emulator runs for half-step HIGHLIGHT / SHADOW TONE (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md).

    python reports/m72_tools/runs.py setup QUAL_DIR GROUP

Stage A is stock X100T 1.11; stage G replays the M72 install plan (reports/m72-prov/plan-a, recorded through the
approved installer by reports/m63_tools/install_plan.py) on experimental build 4. Scenes, exposure and menu helpers
are M70's (reports/m70_tools/runs.py); the bus transaction watch around the shot is M71's. With the M72 picker the
HIGHLIGHT and SHADOW lists are +2, +1.5, +1, +0.5, 0, -0.5, -1, -1.5, -2, so one selector press is half a step:
tab2(row, 2 * level). Every run peeks the stock setting fields, the mod's two half values and its tone report."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m70_tools import runs as m70  # noqa: E402
from m70_tools.runs import M125, M500, FINE_RAW, D, OK, BACK, tab2  # noqa: E402
from m71_tools.runs import BW  # noqa: E402

import json  # noqa: E402

# plan-a: runs before the RAW CONVERSION suspension; plan-b: batches 3-5 (keys 100-199 left as stock: Velvia's half steps
# were not applied, batch 5); plan-c: the second key block mixed too; plan-d: keys 200-224 mixed too (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md)
PLAN = 'plan-d'
# x100t_fx_values[20..21] and x100t_fx_tone[8] from the plan's own symbols. Batches 1-3 peeked plan-a's 0x5dea98 for the
# tone report; in plan-b (32 bytes longer) it is at 0x5deab8, so those plan-b peeks read the word block before it.
_SYMBOLS = json.loads((Path(__file__).resolve().parents[1] / 'm72-prov' / PLAN / 'plan.json').read_text())['symbols']
VALUES, TONE = _SYMBOLS['x100t_fx_values'] + 4 * 20, _SYMBOLS['x100t_fx_tone']
MOD = [f'PEEK:{VALUES:#x}:8', f'PEEK:{TONE:#x}:32']
M250 = ['S:shutter_speed_dial:250', 'S:aperture_ring:8']
RAW = FINE_RAW + [BACK, 'R:50']                         # IMAGE QUALITY FINE+RAW, then out of the menu


def hl(level):
    return tab2(3, round(2 * level)) if level else []


def sh(level):
    return tab2(4, round(2 * level)) if level else []


def again(row, n, at=3):
    """A second change in SHOOTING MENU 2: the menu reopens on the row last changed (`at`), so move to `row` from there
    (runs m72-b-* of attempt nav1 used tab2 again and reached SHOOTING MENU 3 > DISP. CUSTOM SETTING instead)."""
    way = 'up' if n > 0 else 'down'
    move = [D] * (row - at) if row >= at else ['P:selector.up::4'] * (at - row)
    return [OK] + move + [OK, 'R:50'] + [f'P:selector.{way}::4'] * abs(n) + ['R:50', OK, 'R:50', BACK, 'R:50']


def both(h, s):
    if not h:
        return sh(s)
    return hl(h) + (again(4, round(2 * s)) if s else [])


def stock_tab2(row, level):
    """Stock's 5-entry list: one press per level (attempt nav1 pressed twice per level and landed elsewhere)."""
    return tab2(row, level) if level else []


def run(stage, scene, settings, exposure=M500, pre=()):
    """Settings, then fields and mod peeks, then a bus watch around the shot only, then the card."""
    steps = ['R:100'] + list(exposure) + list(pre) + list(settings) + m70.FIELDS + MOD + ['R:100', BW, 'SHOT', 'R:100', 'BWE',
                                                                                         'SAVE'] + MOD
    return stage, scene, steps


def name(level):
    return '%+g' % level if level else '0'


LEVELS = [x / 2 for x in range(-4, 5)]
GROUPS = {
    'hl': {f'm72-hl{name(v)}': run('G', 'm70-tone', hl(v)) for v in LEVELS},
    'sh': {f'm72-sh{name(v)}': run('G', 'm70-tone', sh(v), exposure=M125) for v in LEVELS},
    'both': {f'm72-b-hl{name(h)}-sh{name(s)}': run('G', 'm70-tone', both(h, s), exposure=M250)
             for h, s in ((1.5, -1.5), (0.5, 0.5), (-0.5, 1.5), (-1.5, -0.5), (1, -1), (1.5, -1), (1, -1.5), (2, -2), (0, 0))},
    'stock': {**{f'm72-a-hl{name(v)}': run('A', 'm70-tone', stock_tab2(3, v)) for v in (-2, -1, 0, 1, 2)},
              **{f'm72-a-sh{name(v)}': run('A', 'm70-tone', stock_tab2(4, v), exposure=M125) for v in (-2, -1, 1, 2)}},
    'scenes': {**{f'm72-n-{sc[4:]}-hl{name(v)}': run('G', sc, hl(v), exposure=M250)
                  for sc in ('m70-nature', 'm70-skin', 'm70-detail') for v in (0, 0.5, 1, 1.5)},
               **{f'm72-n-{sc[4:]}-sh{name(v)}': run('G', sc, sh(v), exposure=M250)
                  for sc in ('m70-nature', 'm70-skin') for v in (-1, -0.5, 0)}},
    'raw': {'m72-r-hl+1': run('G', 'm70-tone', RAW + hl(1)), 'm72-r-hl+1.5': run('G', 'm70-tone', RAW + hl(1.5)),
            'm72-r-hl+2': run('G', 'm70-tone', RAW + hl(2)), 'm72-r-a-hl+1': run('A', 'm70-tone', RAW + stock_tab2(3, 1))},
    # state: +1.5 then stock +1 chosen in the same list (half step cleared); +1.5 then HIGHLIGHT reopened and closed
    # unchanged (kept); +0.5 HL with SHADOW changed (HL kept); shutter extremes of the qualified range
    'state': {'m72-s-hl+1.5-then+1': run('G', 'm70-tone', hl(1.5) + again(3, -1)),
              'm72-s-hl+1.5-reopen': run('G', 'm70-tone', hl(1.5) + again(3, 0)),
              'm72-s-hl+0.5-then-sh-1': run('G', 'm70-tone', hl(0.5) + again(4, -2), exposure=M250),
              'm72-s-hl+1.5-60': run('G', 'm70-tone', hl(1.5), exposure=['S:shutter_speed_dial:60', 'S:aperture_ring:16']),
              'm72-s-hl+1-60': run('G', 'm70-tone', hl(1), exposure=['S:shutter_speed_dial:60', 'S:aperture_ring:16'])},
}

# RAW CONVERSION (M68's completion harness, reports/m68_tools/conv_runs.py): a FINE+RAW shot with the half step, then
# the RAF developed AS SHOT from playback and stored. The tone report before and after shows whether development looks
# the grid up and whether the half step reached it.
def conversion(settings, exposure=M500):
    from m68_tools.conv_runs import open_from_playback, store
    steps = (['R:100'] + list(exposure) + RAW + list(settings) + m70.FIELDS + MOD + ['R:100', 'SHOT', 'R:100'] + MOD +
             open_from_playback() + MOD + store(2) + MOD)
    return 'G', 'm70-tone', steps


GROUPS['conv'] = {'m72-c-hl+1.5': conversion(hl(1.5)), 'm72-c-hl+1': conversion(hl(1)), 'm72-c-hl0': conversion([])}
# plan-b (conversion suspension): HIGHLIGHT at 1/250 s, where the 21 steps show it (1/500 s keeps every step at or below
# 129, as M70 found); the conversions again at 1/250 s, so a leak would show in pixels
GROUPS['hl250'] = {f'm72-h-hl{name(v)}': run('G', 'm70-tone', hl(v), exposure=M250) for v in LEVELS}
GROUPS['conv250'] = {f'm72-cb-hl{name(v)}': conversion(hl(v), exposure=M250) for v in (0, 1, 1.5)}
# Q: the experimental runner has no rear command-dial input, which Q uses to change a value, so Q is checked for display
# only: a half step chosen in SHOOTING MENU 2, then Q opened on its tiles (screenshots), then closed
QUICK = ['P:quick_menu_button', 'R:60', 'P:quick_menu_button', 'R:40']
GROUPS['q'] = {'m72-q-hl+1.5-sh-0.5': ('G', 'm70-tone', ['R:100'] + hl(1.5) + again(4, -1) + m70.FIELDS + MOD + QUICK),
               'm72-q-hl+1': ('G', 'm70-tone', ['R:100'] + hl(1) + m70.FIELDS + MOD + QUICK)}
# the conversion again with the plan-b tone report peeked at its plan-b address (TONE above)
GROUPS['conv250t'] = {'m72-ct-hl+1.5': conversion(hl(1.5), exposure=M250)}
GROUPS['stock250'] = {f'm72-ah-hl{name(v)}': run('A', 'm70-tone', stock_tab2(3, v), exposure=M250) for v in (-2, -1, 0, 1, 2)}
# Films (M65 picker path m70.film, which also sets FINE+RAW): half steps on other films, whose grid variant may differ
# from PROVIA's; measure.py reports the grid keys, and half-step tables are checked against every variant afterwards
GROUPS['films'] = {f'm72-f-{nm}-hl{name(v)}': run('G', 'm70-tone', m70.film(f) + hl(v), exposure=M250)
                   for f, nm in ((3, 'velvia'), (13, 'chrome'), (20, 'acros')) for v in (1, 1.5, 2)}
# plan-c verification: Velvia (second key block) and the other films at the half step, PROVIA half steps and an
# integer compared with their plan-b photographs, and the conversion suspension again
GROUPS['planc'] = {
    **{f'm72-p3-f-{nm}-hl{name(v)}': run('G', 'm70-tone', m70.film(f) + hl(v), exposure=M250)
       for f, nm, vs in ((3, 'velvia', (1, 1.5, 2)), (13, 'chrome', (1.5,)), (20, 'acros', (1.5,))) for v in vs},
    **{f'm72-p3-h-hl{name(v)}': run('G', 'm70-tone', hl(v), exposure=M250) for v in (-0.5, 1, 1.5)},
    'm72-p3-sh-1.5': run('G', 'm70-tone', sh(-1.5), exposure=M125),
    'm72-p3-b-hl+1.5-sh-1.5': run('G', 'm70-tone', both(1.5, -1.5), exposure=M250),
    'm72-p3-ct-hl+1.5': conversion(hl(1.5), exposure=M250)}
# plan-d verification: the same cases as planc, with keys 200-224 mixed (m72-p4-*)
GROUPS['pland'] = {name.replace('m72-p3-', 'm72-p4-'): spec for name, spec in GROUPS['planc'].items()}
# plan-d: the combined half steps again, since keys 200-224 change the combined photograph (m72-p4-b-*)
GROUPS['bothd'] = {name.replace('m72-b-', 'm72-p4-b-'): spec for name, spec in GROUPS['both'].items()
                   if name != 'm72-b-hl+1.5-sh-1.5'}
# plan-d: every single-control half level again (HL at 1/250 s, SH at 1/125 s), m72-p4-h-* and m72-p4-sh*
GROUPS['halvesd'] = {**{f'm72-p4-h-hl{name(v)}': run('G', 'm70-tone', hl(v), exposure=M250) for v in (-1.5, 0.5)},
                     **{f'm72-p4-sh{name(v)}': run('G', 'm70-tone', sh(v), exposure=M125) for v in (-0.5, 0.5, 1.5)}}
CONV_ARGS = ' --save-on-supply-off'

# Multi-frame capture first divergence (the private upstream repository issue a private upstream change; X100T_M59_BLOCKER_RESOLUTION.md: with CL a held full press
# saves no file). Stock, bus watch over the still engine and live-view bank from before the press: one SHOT, and the
# DRIVE menu's CONTINUOUS row (CL, M59's m59-b-drive-menu path) with the full press held. The two ordered transaction
# streams are compared for their first difference (reports/m72_tools/first_divergence.py).
CONTINUOUS_WORD = 'PEEK:0xca2710:4'                  # 0xca2704 + 0x0c (still_effects.py report['continuous_word'])
DRIVE_CL = ['P:drive_button', 'R:50', 'P:selector.down::4', 'R:50', 'P:menu_ok_button', 'R:100']
GROUPS['multi'] = {
    'm72-m-single': ('A', 'm70-tone', ['R:100'] + M500 + [CONTINUOUS_WORD, BW, 'SHOT', 'R:100', 'BWE', CONTINUOUS_WORD, 'SAVE']),
    'm72-m-cl': ('A', 'm70-tone', ['R:100'] + M500 + DRIVE_CL + [CONTINUOUS_WORD, BW, 'P:shutter_button:full:800', 'R:300', 'BWE',
                                                                CONTINUOUS_WORD, 'UNTILJPG:1:600', 'SAVE']),
}

RUN_ONE = m70.RUN_ONE.replace('reports/m67-prov/plan-final', 'reports/m72-prov/' + PLAN).replace('# M70:', '# M72:')


def setup(qual, group):
    m70.GROUPS.update(GROUPS)
    m70.RUN_ONE = RUN_ONE
    m70.setup(qual, group)
    if group in ('conv', 'conv250', 'conv250t', 'planc', 'pland'):
        for name in (n for n in GROUPS[group] if group not in ('planc', 'pland') or '-ct-' in n):
            args = Path(qual) / f'{name}-args.txt'
            args.write_bytes(args.read_bytes().rstrip(b'\r\n') + CONV_ARGS.encode() + b'\n')


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])
