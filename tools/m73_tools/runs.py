# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: experimental emulator runs for half-step tone qualification (X100T_M73_TONE_QUALIFICATION.md). No camera.

    python reports/m73_tools/runs.py x QUAL GROUP     # writes QUAL/NAME-{stage,args,steps[,plan]}.txt and QUAL/GROUP.txt

Uses the M72 helpers (hl, sh, both, run, RAW) and M70's film / ISO navigation. Plan-d (the M72 final plan) unless a
run names another. SHOOTING MENU 1 (m73-nav-menu1): row 1 ISO, row 4 DYNAMIC RANGE (popup AUTO, 100%, 200%, 400%, top
to bottom; 200% and 400% are dimmed below ISO 400 / 800, m73-nav-dr), row 5 FILM SIMULATION."""
import shutil
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m70_tools import runs as m70  # noqa: E402
from m72_tools import runs as m72  # noqa: E402

OK, D, BACK = 'P:menu_ok_button', 'P:selector.down::4', 'P:disp_back_button'
RUN_ONE = (Path(__file__).parent / 'run-one.sh.in').read_bytes()
F16 = ['S:shutter_speed_dial:500', 'S:aperture_ring:16']   # two stops below M500 (f/8), for ISO 800 and up


def dr(n, at=0):
    """SHOOTING MENU 1 row 4 popup from the booted 100%: n steps down (1 = 200%, 2 = 400%, -1 = AUTO). The menu reopens
    on the row last changed (`at`; 1 after an ISO change)."""
    way = 'down' if n > 0 else 'up'
    return [OK] + [D] * (4 - at) + [OK, 'R:50'] + [f'P:selector.{way}::4'] * abs(n) + ['R:50', OK, 'R:50', BACK, 'R:50']


ISO_STEPS = {400: 3, 800: 6, 1600: 9, 3200: 12, 6400: 15}
DR_STEPS = {'dr200': 1, 'dr400': 2, 'drauto': -1}
DR_ISO = {'dr200': 400, 'dr400': 800, 'drauto': 200}
SET = [('hl', 1), ('hl', 1.5), ('hl', 2), ('hl', -0.5), ('hl', -1), ('sh', -1), ('sh', -1.5), ('sh', -2)]


def tone(kind, v):
    return m72.hl(v) if kind == 'hl' else m72.sh(v)


def exposure(iso):
    return F16 if iso >= 800 else m72.M500


GROUPS = {}
# Dynamic range: each DR at its lowest accepted ISO; stock integer identity at HL +1 (stage A)
GROUPS['dr'] = {}
for d, k in DR_STEPS.items():
    pre = (m70.iso(ISO_STEPS[DR_ISO[d]]) + dr(k, 1)) if DR_ISO[d] > 200 else dr(k)
    for kind, v in SET:
        GROUPS['dr'][f'm73-q-{d}-{kind}{m72.name(v)}'] = m72.run('G', 'm70-tone', tone(kind, v), exposure(DR_ISO[d]), pre)
    GROUPS['dr'][f'm73-q-{d}-b-hl+1.5-sh-1.5'] = m72.run('G', 'm70-tone', m72.both(1.5, -1.5), exposure(DR_ISO[d]), pre)
    GROUPS['dr'][f'm73-q-{d}-a-hl+1'] = m72.run('A', 'm70-tone', m72.stock_tab2(3, 1), exposure(DR_ISO[d]), pre)
# ISO at DR100: HL +1 / +1.5 / +2 and SH -1.5 (betweenness and keys)
GROUPS['iso'] = {}
for i in (400, 800, 1600, 3200):
    for kind, v in (('hl', 1), ('hl', 1.5), ('hl', 2), ('sh', -1.5)):
        GROUPS['iso'][f'm73-q-iso{i}-{kind}{m72.name(v)}'] = m72.run('G', 'm70-tone', tone(kind, v), exposure(i),
                                                                     m70.iso(ISO_STEPS[i]))
# Films not covered in M72 (PROVIA, Velvia, CLASSIC CHROME, ACROS were): HL +1 / +1.5 / +2 at 1/250 s
FILMS = {1: 'astia', 12: 'neghi', 11: 'negstd', 14: 'eterna', 15: 'classicneg', 16: 'bleach', 17: 'nostalgic',
         18: 'reala', 21: 'acros-ye', 22: 'acros-r', 23: 'acros-g', 7: 'mono', 9: 'mono-ye', 8: 'mono-r', 10: 'mono-g',
         5: 'sepia'}
GROUPS['films'] = {f'm73-q-f-{n}-hl{m72.name(v)}': m72.run('G', 'm70-tone', m72.hl(v), m72.M250, m70.film(f))
                   for f, n in FILMS.items() for v in (1, 1.5, 2)}
# RAW+JPEG on plan-d: half step vs its anchor (M72's RAW check was on plan-b, before keys 200-224 mixed)
GROUPS['raw'] = {**{f'm73-q-r-hl{m72.name(v)}': m72.run('G', 'm70-tone', m72.hl(v), m72.M500, m72.RAW) for v in (1, 1.5)},
                 **{f'm73-q-r-sh{m72.name(v)}': m72.run('G', 'm70-tone', m72.sh(v), m72.M500, m72.RAW) for v in (-1, -1.5)},
                 'm73-q-r-b-hl+1.5-sh-1.5': m72.run('G', 'm70-tone', m72.both(1.5, -1.5), m72.M500, m72.RAW),
                 'm73-q-r-b-hl+1-sh-1': m72.run('G', 'm70-tone', m72.both(1, -1), m72.M500, m72.RAW),
                 'm73-q-r-a-hl+1': m72.run('A', 'm70-tone', m72.stock_tab2(3, 1), m72.M500, m72.RAW)}

# Command dial in Q (ROT:command_dial:n turns the declared encoder by n Gray-code cycles, one detent each; m73-cd-probe).
# Q opens on SELECT CUSTOM SETTING; HIGHLIGHT TONE is two rows down, SHADOW TONE one more to the right. A left turn
# raises the tone level by one list step (m73-cd-q-hl). The Q button leaves Q.
QOPEN, QEXIT, QBACK = ['P:quick_menu_button', 'R:60'], ['P:quick_menu_button', 'R:60'], [BACK, 'R:60']
QH, QS = [D, 'R:20', D, 'R:20'], [D, 'R:20', D, 'R:20', 'P:selector.right::4', 'R:20']


def turn(steps):
    return [f'ROT:command_dial:{-1 if steps > 0 else 1}', 'R:20'] * abs(steps)


def q_tone(h=0, s=0, half=True, leave=QEXIT):
    k = 2 if half else 1
    out = QOPEN + (QH + turn(round(k * h)) if h else [])
    if s:
        out += (['P:selector.right::4', 'R:20'] if h else QS) + turn(round(k * s))
    return out + leave


GROUPS['q'] = {
    'm73-c-q-hl+1.5': m72.run('G', 'm70-tone', q_tone(1.5)),
    'm73-c-q-hl-0.5': m72.run('G', 'm70-tone', q_tone(-0.5)),
    'm73-c-q-hl+2': m72.run('G', 'm70-tone', q_tone(2)),
    'm73-c-q-sh-1.5': m72.run('G', 'm70-tone', q_tone(0, -1.5), exposure=m72.M125),
    'm73-c-q-b-hl+1.5-sh-1.5': m72.run('G', 'm70-tone', q_tone(1.5, -1.5)),
    'm73-c-q-back-hl+1.5': m72.run('G', 'm70-tone', q_tone(1.5, leave=QBACK)),
    'm73-c-q-from1.5-hl+1': m72.run('G', 'm70-tone', m72.hl(1.5) + QOPEN + QH + turn(-1) + QEXIT),
    'm73-c-q-from1-hl+1.5': m72.run('G', 'm70-tone', m72.hl(1) + QOPEN + QH + turn(1) + QEXIT),
    'm73-c-q-wrap-hl-2': m72.run('G', 'm70-tone', QOPEN + QH + turn(5) + QEXIT),
    'm73-c-q-a-hl+1': m72.run('A', 'm70-tone', q_tone(1, half=False)),
    'm73-c-q-a-hl-1': m72.run('A', 'm70-tone', q_tone(-1, half=False)),
}
# Recipes, C1-C7 and a restored settings file (X100T_M73_TONE_QUALIFICATION.md, settings paths). Card: tone.json
# (A_TONE HL +1.5 / SH -0.5, B_INT HL +1 / SH 0, C_OLD HL 1.0 / SH -1, D_BAD HL 1.25: refused). RECIPES is SHOOTING
# MENU 6's second row (custom_run RECIPES_ROW 36, 7 rows a tab); the list is in file-name order.
CARD = DEV / 'reports/m73-prov/cards/tone.json'
SEED = '<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual72/m72-p4-h-hl+1.5/save0'


def recipe(position):
    return ([OK, 'P:selector.left::4'] + [D] * 5 + ['P:selector.right::4', D, OK, 'R:50'] + [D] * position +
            ['R:30', OK, 'R:100', BACK, 'R:30', BACK, 'R:50'])


GROUPS['settings'] = {
    'm73-s-recipe-hl+1.5-sh-0.5': m72.run('G', 'm70-tone', recipe(0)),
    'm73-s-recipe-from1.5-hl+1': m72.run('G', 'm70-tone', m72.hl(1.5) + recipe(1)),
    'm73-s-recipe-old-hl+1-sh-1': m72.run('G', 'm70-tone', recipe(2)),
    'm73-s-recipe-bad-hl0': m72.run('G', 'm70-tone', recipe(3)),
    'm73-s-c1-from1.5-hl0': m72.run('G', 'm70-tone', m72.hl(1.5) + QOPEN + turn(-1) + QEXIT),
    'm73-s-cold-hl0': m72.run('G', 'm70-tone', []),
    'm73-s-cold-q-hl+1': m72.run('G', 'm70-tone', QOPEN + QH + turn(2) + QEXIT),
    'm73-s-cold-q-hl+1.5': m72.run('G', 'm70-tone', QOPEN + QH + turn(3) + QEXIT),
}
SETTINGS_ARGS = {n: f' --card-json {CARD.as_posix()}' for n in GROUPS['settings'] if '-recipe-' in n}
SETTINGS_ARGS.update({n: f' --card-file FUJIMOD/FXSETS.BIN={SEED}/FXSETS.BIN --card-file FUJIMOD/FXSETS.ALT={SEED}/FXSETS.ALT'
                      for n in GROUPS['settings'] if '-cold-' in n})
# M73 Track D (X100T_M73_RECIPE_IMPROVEMENTS.md): RECIPES opens on the active recipe (plan-e). The list is opened, then
# OK at once applies the row under the cursor; the active file (x100t_fx_select words 48-51) and the values show which.
SELECT_PEEK = ['PEEK:0x5f18c0:16', 'PEEK:0x5f2c00:88']        # active file name; effect values (same in plan-d and -e)
OPEN_LIST = [OK, 'R:50', 'P:selector.left::4'] + [D] * 5 + ['P:selector.right::4', D, 'R:30', OK, 'R:60']


REOPEN = [OK, 'R:50', OK, 'R:60']       # the menu reopens on RECIPES after a recipe was applied there (m73-r-pilot, s25)


def cursor_run(before, after):
    return ('G', 'm70-tone', ['R:100'] + before + SELECT_PEEK + (REOPEN if before else OPEN_LIST) + after + ['R:60'] + SELECT_PEEK + [BACK, 'R:30', BACK, 'R:60'])


GROUPS['cursor'] = {
    'm73-r-pilot-active2-show': cursor_run(recipe(2), []),
    'm73-r-none-ok': cursor_run([], [OK, 'R:100']),
    'm73-r-active2-ok': cursor_run(recipe(2), [OK, 'R:100']),
    'm73-r-active1-ok': cursor_run(recipe(1), [OK, 'R:100']),
    'm73-r-plan-d-active2-ok': cursor_run(recipe(2), [OK, 'R:100']),
}
for _n in GROUPS['cursor']:
    SETTINGS_ARGS[_n] = f' --card-json {CARD.as_posix()}'
CURSOR_PLANS = {n: ('plan-d' if 'plan-d' in n else '../m73-prov/plan-e') for n in GROUPS['cursor']}
# plan-e (above) answered the setting read and left the cursor on row 0: a failed attempt, kept. plan-f answers the
# setting-to-key translation (x100t_translate_entry).
GROUPS['cursorf'] = {
    'm73-r-f-active2-show': cursor_run(recipe(2), []),
    'm73-r-f-none-ok': cursor_run([], [OK, 'R:100']),
    'm73-r-f-active2-ok': cursor_run(recipe(2), [OK, 'R:100']),
    'm73-r-f-active1-ok': cursor_run(recipe(1), [OK, 'R:100']),
    'm73-r-f-active2-down-ok': cursor_run(recipe(2), ['P:selector.up::4', 'R:30', OK, 'R:100']),
    'm73-r-f-active2-back': cursor_run(recipe(2), [BACK, 'R:60']),
}
for _n in GROUPS['cursorf']:
    SETTINGS_ARGS[_n] = f' --card-json {CARD.as_posix()}'
    CURSOR_PLANS[_n] = '../m73-prov/plan-f'

# plan-f identity: the shipped M73 image changes only the RECIPES cursor; these shots must equal plan-d's byte for byte
# (same scene and steps as the m73-q-iso / dr groups' counterparts are not reused: plan-d controls run beside them).
GROUPS['planf'] = {}
for _plan in ('plan-d', 'plan-f'):
    for _kind, _v in (('hl', 1.5), ('sh', -1.5), ('hl', -0.5)):
        GROUPS['planf'][f'm73-f-{_plan}-{_kind}{m72.name(_v)}'] = m72.run('G', 'm70-tone', tone(_kind, _v))
    GROUPS['planf'][f'm73-f-{_plan}-b-hl+1.5-sh-1.5'] = m72.run('G', 'm70-tone', m72.both(1.5, -1.5))
    for _n in GROUPS['planf']:
        CURSOR_PLANS.setdefault(_n, 'plan-d' if '-plan-d-' in _n else '../m73-prov/plan-f')

# Track C (X100T_M73_NOISE_REDUCTION.md): stock NOISE REDUCTION -2..+2 (SHOOTING MENU 2 row 5) at ISO 200, and -2 / 0 /
# +2 at ISO 800 and 3200; stage A (stock), a bus watch over the still engine and live-view bank around the shot only
# (M71's around_shot). Compared with reports/m72_tools/bus_diff.py.
from m71_tools import runs as m71  # noqa: E402
GROUPS['nr'] = {}
for _iso, _levels in ((200, (-2, -1, 1, 2)), (800, (-2, 0, 2)), (3200, (-2, 0, 2))):
    for _lv in _levels:
        _pre = m70.iso(ISO_STEPS[_iso]) if _iso > 200 else []
        GROUPS['nr'][f'm73-n-iso{_iso}-nr{_lv:+d}'.replace('+0', '0')] = (
            'A', 'm70-tone', m71.around_shot(_pre + (m70.tab2(5, _lv) if _lv else [])))

# Track E multi-frame (X100T_M73_MULTIFRAME_CAPTURE.md): a genuine held CL press with the mod (plan-f) at HL +1.5, shorter
# than M72's stock m72-m-cl (full:200, no bus watch); every frame's pixels against the single plan-f HL +1.5 shot
# (m73-f-plan-f-hl+1.5). One press, not repeated single presses.
GROUPS['multi'] = {
    'm73-m-cl-hl+1.5': ('G', 'm70-tone', ['R:100'] + m72.M500 + m72.hl(1.5) + m72.DRIVE_CL +
                        [m72.CONTINUOUS_WORD, 'P:shutter_button:full:200', 'R:300', m72.CONTINUOUS_WORD, 'UNTILJPG:1:600', 'SAVE']),
}
CURSOR_PLANS['m73-m-cl-hl+1.5'] = '../m73-prov/plan-f'

# m73-s-recipe-from1.5-hl+1 (kept, failed harness attempt): after m72.hl the menu reopens on SHOOTING MENU 2, so recipe()'s
# five tab steps reached SET-UP 1 and OK set TIME DIFFERENCE to LOCAL; no recipe was applied. From menu 2, four steps.
def recipe_from_tab2(position):
    return ([OK, 'P:selector.left::4'] + [D] * 4 + ['P:selector.right::4', D, OK, 'R:50'] + [D] * position +
            ['R:30', OK, 'R:100', BACK, 'R:30', BACK, 'R:50'])


GROUPS['settings2'] = {
    'm73-s2-recipe-from1.5-hl+1': m72.run('G', 'm70-tone', m72.hl(1.5) + recipe_from_tab2(1)),
    'm73-s2-recipe-from-0.5-hl+1.5-sh-0.5': m72.run('G', 'm70-tone', m72.hl(-0.5) + recipe_from_tab2(0)),
}
for _n in GROUPS['settings2']:
    SETTINGS_ARGS[_n] = f' --card-json {CARD.as_posix()}'

# Monochrome films, HIGHLIGHT (the m73-q-f-mono*/sepia* runs set SHADOW: COLOR is dimmed and skipped, so the row
# count of m72.hl reached SHADOW TONE; kept and measured as SHADOW with measure.py --hl-row-was-shadow). With COLOR
# skipped, HIGHLIGHT TONE is two rows below the first.
MONO = {k: v for k, v in FILMS.items() if v.startswith('mono') or v == 'sepia'}
GROUPS['monohl'] = {f'm73-q-fm-{n}-hl{m72.name(v)}': m72.run('G', 'm70-tone', m70.tab2(2, round(2 * v)), m72.M250, m70.film(f))
                    for f, n in MONO.items() for v in (1, 1.5, -1.5)}

def setup(qual, group, plan=None):
    qual = Path(qual)
    qual.mkdir(parents=True, exist_ok=True)
    (qual / 'run-one.sh').write_bytes(RUN_ONE)
    (qual / 'batch.sh').write_bytes(m70.BATCH.format(qual=qual.name).encode())
    for name, (stage, scene, steps) in GROUPS[group].items():
        shutil.copyfile(m70.SCENES / f'{scene}.bmp', qual / f'scene-{name}.bmp')
        (qual / f'{name}-stage.txt').write_bytes(stage.encode() + b'\n')
        extra = SETTINGS_ARGS.get(name, '')
        (qual / f'{name}-args.txt').write_bytes(f'--sensor-scene m60/{qual.name}/scene-{name}.bmp{extra}\n'.encode())
        (qual / f'{name}-steps.txt').write_bytes((' '.join(steps) + '\n').encode())
        plan_of = plan or CURSOR_PLANS.get(name)
        if plan_of:
            (qual / f'{name}-plan.txt').write_bytes(plan_of.encode() + b'\n')
    (qual / f'{group}.txt').write_bytes(('\n'.join(GROUPS[group]) + '\n').encode())
    print(len(GROUPS[group]), 'runs in', qual)


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)

