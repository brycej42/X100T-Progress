# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: experimental-emulator runs (X100T_M76_*.md).

    python reports/m76_tools/runs.py setup QUAL_DIR GROUP

Built on M75's runner setup (scenes, cards, batch); groups and plans are M76's. Manual focus and M500 exposure as M75.
Plans: m75-prov/plan-size5 (the M75 image) and m76-prov/plan-* (M76 builds)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m75_tools import runs as m75  # noqa: E402
from m73_tools import runs as m73  # noqa: E402
from m70_tools.runs import M500, D, OK, BACK  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
m75.RUN_ONE = (Path(__file__).parent / 'run-one.sh.in').read_bytes()
GROUPS, PLANS, ARGS, CARDS = m75.GROUPS, m75.PLANS, m75.ARGS, m75.CARDS
M75_GROUPS = {_g: dict(_v) for _g, _v in GROUPS.items()}
for _g in list(GROUPS):
    del GROUPS[_g]
OZ, SIZE5 = 'm76-prov/plan-oz', 'm75-prov/plan-size5'
RECIPE_CARD = f" --card-json {m73.CARD.as_posix()}"
MF = m75.MF
LEFT, RIGHT, UP = 'P:selector.left::4', 'P:selector.right::4', 'P:selector.up::4'
MENU6 = [OK, 'R:50', LEFT] + [D] * 5 + [RIGHT, 'R:30']          # SHOOTING MENU 6, row 0 (M73 recipe())

# Exploration on both plans: SHOOTING MENU 6 rows with the recipe card (layout for M76 and a plan-oz screen check).
GROUPS['menu6'] = {}
for _p, _plan in (('oz', OZ), ('s5', SIZE5)):
    _n = f'm76-x-menu6-{_p}'
    GROUPS['menu6'][_n] = ('G', 'm70-tone', ['R:100'] + MENU6 + [D, 'R:20'] * 14 + [BACK, 'R:30'])
    PLANS[_n] = _plan
    ARGS[_n] = RECIPE_CARD



def row6(row, after, settle='R:60'):
    """SHOOTING MENU 6 row (0 FILM EFFECTS .. 9 COMPARE WITH CURRENT, m76-x-menu6-*), OK, then the given keys."""
    return MENU6 + [D] * row + ['R:30', OK, settle] + list(after)


SHOT = ['R:100', 'SHOT', 'R:100', 'SAVE']
# Recipe operations, the same keys on both plans (outputs compared byte for byte; screenshots show each dialog).
OPS = {
    'apply1': m73.recipe(1),
    'save': row6(2, ['R:60', OK, 'R:100', UP, 'R:30', OK, 'R:150', BACK, 'R:30', BACK, 'R:60']),
    'dup0': row6(4, [OK, 'R:80', UP, 'R:30', OK, 'R:150', BACK, 'R:30', BACK, 'R:60']),
    'del3': row6(5, [D, D, D, 'R:30', OK, 'R:80', UP, 'R:30', OK, 'R:150', BACK, 'R:30', BACK, 'R:60']),
    'upd0': m73.recipe(0) + ['R:60', 'Z:hl'] + row6(6, [OK, 'R:80', UP, 'R:30', OK, 'R:150', BACK, 'R:30', BACK, 'R:60']),
    'cmp': m73.recipe(2) + ['R:60'] + row6(9, ['R:100', D, 'R:30', D, 'R:30', D, 'R:30', BACK, 'R:30', BACK, 'R:30', BACK, 'R:60']),
}
GROUPS['ops'] = {}
for _p, _plan in (('oz', OZ), ('s5', SIZE5)):
    for _op, _keys in OPS.items():
        _keys = [k for k in _keys if k != 'Z:hl'] if 'Z:hl' not in _keys else (
            _keys[:_keys.index('Z:hl')] + m73.m72.hl(1.5) + _keys[_keys.index('Z:hl') + 1:])
        _n = f'm76-o-{_op}-{_p}'
        GROUPS['ops'][_n] = ('G', 'm70-tone', ['R:100'] + MF + list(M500) + _keys + SHOT)
        PLANS[_n] = _plan
        ARGS[_n] = RECIPE_CARD


# Track C, Q IMAGE SIZE (X100T_M76_Q_ASPECT.md), plan-q: Q's own picker node gains the added choices. Q opens on SELECT
# CUSTOM SETTING; IMAGE SIZE is the second tile of the second row (M75 m75-qn-*). Each command-dial detent is one choice.
QPLAN = 'm76-prov/plan-q'
_sym = json.loads((DEV / 'reports' / QPLAN / 'plan.json').read_text())['symbols']
QPEEK = [f'PEEK:{_sym["x100t_shape_ratio"]:#x}:4', f'PEEK:{_sym["x100t_shape_report"]:#x}:32', 'PEEK:0xca2704:0x80']
QTILE = ['P:quick_menu_button', 'R:60', D, 'R:20', RIGHT, 'R:30']
QLEAVE = ['P:quick_menu_button', 'R:60']


def turns(n, settle='R:30'):
    return [f'ROT:command_dial:{1 if n > 0 else -1}', settle] * abs(n)


def qrun(before, inside, leave=QLEAVE, after=()):
    return ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + list(before) + ['R:50'] + QTILE + list(inside) + list(leave) +
            ['R:100'] + QPEEK + SHOT + QPEEK + list(after))


GROUPS['q'] = {
    'm76-q-show-L6524': qrun(m75.nsize('L65:24'), []),
    'm76-q-cycle-right': qrun([], turns(18)),
    'm76-q-cycle-left': qrun([], turns(-18)),
    'm76-q-pick-L6524': qrun([], turns(3)),
    'm76-q-pick-M54': qrun([], turns(11)),
    'm76-q-pick-S43-left': qrun([], turns(-2)),
    'm76-q-6524-to-32': qrun(m75.nsize('L65:24'), turns(-3)),
    'm76-q-6524-to-169': qrun(m75.nsize('L65:24'), turns(-2)),
    'm76-q-back': qrun([], turns(3), leave=[BACK, 'R:60']),
    'm76-q-persist-S6524': qrun([], turns(-3), after=m75.m74.POWER_CYCLE + ['R:100'] + list(M500) + MF + ['R:100'] + QPEEK + SHOT + QPEEK),
}
for _n in GROUPS['q']:
    PLANS[_n] = QPLAN


# plan-q2: the added Q records carry no glyph (plan-q drew the label over the 3:2 badge, m76-q-show-L6524).
Q2PLAN = 'm76-prov/plan-q2'
GROUPS['q2'] = {
    'm76-q2-show-L6524': qrun(m75.nsize('L65:24'), []),
    'm76-q2-cycle-right': qrun([], turns(18, 'R:40')),
    'm76-q2-pick-M6524': qrun([], turns(9)),
}
for _n in GROUPS['q2']:
    PLANS[_n] = Q2PLAN


# plan-q3: the label is the added Q record's first element (plan-q2's second element was clipped, m76-q2-cycle-right).
GROUPS['q3'] = {
    'm76-q3-show-L6524': qrun(m75.nsize('L65:24'), []),
    'm76-q3-cycle-right': qrun([], turns(18, 'R:40')),
}
for _n in GROUPS['q3']:
    PLANS[_n] = 'm76-prov/plan-q3'


# plan-q4: Q labels without the space (L65:24; 'L 65:24' was clipped in m76-q3-cycle-right). The final Q build: display
# and every selection path again.
GROUPS['q4'] = {
    'm76-q4-show-L6524': qrun(m75.nsize('L65:24'), []),
    'm76-q4-cycle-right': qrun([], turns(18, 'R:40')),
    'm76-q4-cycle-left': qrun([], turns(-18, 'R:40')),
    'm76-q4-pick-L6524': qrun([], turns(3)),
    'm76-q4-pick-M54': qrun([], turns(11)),
    'm76-q4-pick-S43-left': qrun([], turns(-2)),
    'm76-q4-6524-to-32': qrun(m75.nsize('L65:24'), turns(-3)),
    'm76-q4-back': qrun([], turns(3), leave=[BACK, 'R:60']),
    'm76-q4-persist-S6524': qrun([], turns(-3), after=m75.m74.POWER_CYCLE + ['R:100'] + list(M500) + MF + ['R:100'] + QPEEK + SHOT + QPEEK),
}
for _n in GROUPS['q4']:
    PLANS[_n] = 'm76-prov/plan-q4'


# Track A, development-only text-entry page (plan-text, X100T_FX_DEFINES=X100T_TEXT_ENTRY_DIAGNOSTIC;
# X100T_M76_TEXT_ENTRY_VALIDATION.md). The page is SHOOTING MENU 6's last row (10); its rows TEXT 0, CHARACTER 1,
# DELETE 2, SET 3. The prefill is X100T. Every step is a native key; x100t_fx_text is peeked after each phase.
TPLAN = 'm76-prov/plan-text'
# First attempt: plan-text-value (the text as the TEXT row's right-aligned value; a long text ran past the arrow). Its
# runs were renamed m76-tv-* (same keys); the runs below are on plan-text (the text as the row's label).
TPEEK = ['PEEK:0x5f1a00:0x100']
TOPEN = row6(10, ['R:30'] + TPEEK)


def tchar(key):
    """CHARACTER (page row 1 from the TEXT row), its list opened on the last key chosen, key-th entry, OK."""
    return [D, 'R:20', OK, 'R:60'] + [D, 'R:15'] * key + [OK, 'R:60', UP, 'R:20'] + TPEEK


def trow(row, choice=0):
    """Page row (from TEXT), OK, choice-th entry, OK, then back to TEXT."""
    return [D, 'R:20'] * row + [OK, 'R:60'] + [D, 'R:15'] * choice + [OK, 'R:60'] + [UP, 'R:20'] * row + TPEEK


TLEAVE = [BACK, 'R:40', BACK, 'R:40', BACK, 'R:60']
GROUPS['text'] = {
    # prefill shown; A (key 0) then C (last key 0, +2): X100TAC; LAST CHARACTER: X100TA; SET; leave, open again
    'm76-t-edit-set': ('G', 'm70-tone', ['R:100'] + TOPEN + tchar(0) + tchar(2) + trow(2, 0) + trow(3, 0) + TLEAVE +
                       ['R:60'] + TOPEN + TLEAVE),
    # an edit left with BACK without SET is discarded: open again shows X100T
    'm76-t-cancel': ('G', 'm70-tone', ['R:100'] + TOPEN + tchar(5) + tchar(0) + TLEAVE + ['R:60'] + TOPEN + TLEAVE),
    # ALL CHARACTERS, then SET refused (empty); 16-character limit: 12 more after X100T, the 12th refused
    'm76-t-limits': ('G', 'm70-tone', ['R:100'] + TOPEN + trow(2, 1) + trow(3, 0) + TLEAVE + ['R:60'] + TOPEN +
                     sum((tchar(0) for _ in range(12)), []) + trow(3, 0) + TLEAVE + ['R:60'] + TOPEN + TLEAVE),
    # every character: the list scrolled to its end (SPACE, key 38), '.', '-', '9' chosen
    'm76-t-chars': ('G', 'm70-tone', ['R:100'] + TOPEN + trow(2, 1) + tchar(38) + tchar(0) + [D, 'R:20', OK, 'R:60', UP, 'R:20', OK, 'R:60', UP, 'R:20'] + TPEEK + TLEAVE),
    # the TEXT row's own list shows the text
    'm76-t-text-row': ('G', 'm70-tone', ['R:100'] + TOPEN + [OK, 'R:60', BACK, 'R:40'] + TPEEK + TLEAVE),
}
for _n in GROUPS['text']:
    PLANS[_n] = TPLAN
    ARGS[_n] = RECIPE_CARD


# Track C, further ratios (plan-asp; X100T_M76_ADDITIONAL_ASPECTS.md): each size lists 3:2, 16:9, 1:1, then 65:24, 4:3,
# 5:4, 17:6, 2.35:1, 7:6. Every added choice is chosen natively and shot; M75's choices again (their keys moved); the
# list walked; Q cycled through all 27; a choice kept across a power cycle; one played back.
APLAN = 'm76-prov/plan-rename'      # the default build with the ratios and RENAME RECIPE (plan-asp: the ratios alone)
_asym = json.loads((DEV / 'reports' / APLAN / 'plan.json').read_text())['symbols']
APEEK = [f'PEEK:{_asym["x100t_shape_ratio"]:#x}:4', f'PEEK:{_asym["x100t_shape_report"]:#x}:32', 'PEEK:0xca2704:0x80']
NSIZES6 = [f'{_s}{_r}' for _s in 'LMS' for _r in ('3:2', '16:9', '1:1', '65:24', '4:3', '5:4', '17:6', '2.35:1', '7:6')]


def nsize6(label):
    return [OK, 'R:50', D, D, OK, 'R:50'] + [D] * NSIZES6.index(label) + ['R:20', OK, 'R:50', BACK, 'R:50']


def arun(before, after=()):
    return ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + list(before) + ['R:100'] + APEEK + SHOT + APEEK + list(after))


GROUPS['asp'] = {f"m76-a-{_l.replace(':', 'x').replace('.', 'p')}": arun(nsize6(_l))
                 for _l in NSIZES6 if _l[1:] in ('17:6', '2.35:1', '7:6', '65:24', '5:4')}
GROUPS['asp']['m76-a-list'] = ('G', 'm75-geometry', ['R:100', OK, 'R:50', D, D, OK, 'R:50'] + [D, 'R:20'] * 27 + [BACK, 'R:30', BACK, 'R:30'])
GROUPS['asp']['m76-a-q-cycle'] = ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + QTILE + turns(27, 'R:40') + QLEAVE + ['R:100'] + APEEK)
GROUPS['asp']['m76-a-q-S235'] = arun(QTILE + turns(-2) + QLEAVE)
GROUPS['asp']['m76-a-persist-S235'] = arun(nsize6('S2.35:1'), m75.m74.POWER_CYCLE + ['R:100'] + list(M500) + MF + ['R:100'] + APEEK + SHOT + APEEK)
GROUPS['asp']['m76-a-play-L176'] = arun(nsize6('L17:6'), m75.PLAYBACK)
for _n in GROUPS['asp']:
    PLANS[_n] = APLAN


# Track B, RENAME RECIPE (default build plan-rename; X100T_M76_RECIPE_NAMING.md). Card m76-prov/cards/rename.json:
# A_STREET "STREET 400" (C1's recipe), B_MIXED "Half Tone" (lower case: not opened), C_NONAME (no name), D_LONG (26
# characters: not opened). RENAME RECIPE is SHOOTING MENU 6's row 10; its rows RECIPE 0, NAME 1, CHARACTER 2, DELETE 3,
# SET 4; the cursor is kept on RECIPE between steps. Card files are saved after a shot.
RPLAN = 'm76-prov/plan-rename'
RENAME_CARD = f" --card-json {(DEV / 'reports/m76-prov/cards/rename.json').as_posix()}"
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. '
UPDATE_PEEK = 'PEEK:0x5f1400:0x100'


def rrow(row, moves, settle='R:60'):
    """Page row (from RECIPE), OK, the list cursor moved (down if positive), OK, back to RECIPE."""
    keys = [D, 'R:20'] * row + [OK, 'R:60'] + ([D, 'R:15'] * moves if moves > 0 else [UP, 'R:15'] * -moves)
    return keys + [OK, settle] + [UP, 'R:20'] * row + TPEEK


def rtype(text, last=0):
    """Each character through CHARACTER, whose list opens on the last character chosen."""
    keys = []
    for c in text:
        keys += rrow(2, CHARS.index(c) - last)
        last = CHARS.index(c)
    return keys


ROPEN = row6(10, ['R:30'] + TPEEK)
RSET = rrow(4, 0, 'R:250') + [UPDATE_PEEK]
RLEAVE = [BACK, 'R:40', BACK, 'R:40', BACK, 'R:60']
RLIST = [OK, 'R:60', BACK, 'R:40']                  # the RECIPE list, shown and left
RFAV = row6(3, ['R:40', BACK, 'R:40', BACK, 'R:40', BACK, 'R:60'])   # FAVORITE RECIPES' C1-C7 labels


def rrun(keys):
    return ('G', 'm70-tone', ['R:100'] + list(keys) + SHOT)


GROUPS['rename'] = {
    # STREET 400 -> STREET 800: three LAST CHARACTER, then 8, 0, 0; SET; list and C1 label after
    'm76-r-street': rrun(ROPEN + rrow(0, 0) + rrow(3, 0) * 3 + rtype('800') + RSET + RLIST + TPEEK + RLEAVE + RFAV),
    # lower-case name: not opened; SET refused (empty)
    'm76-r-mixed': rrun(ROPEN + rrow(0, 1) + RSET + RLEAVE),
    # no name: the edit starts empty; N1 inserted as the first member
    'm76-r-noname': rrun(ROPEN + rrow(0, 2) + rtype('N1') + RSET + RLIST + RLEAVE),
    # 26-character name: not opened
    'm76-r-long': rrun(ROPEN + rrow(0, 3) + RSET + RLEAVE),
    # edit, then BACK without SET: nothing written; opened again, the edit starts empty with no recipe, and a text
    # set with no recipe chosen is refused
    'm76-r-cancel': rrun(ROPEN + rrow(0, 0) + rtype('X') + RLEAVE + ['R:60'] + ROPEN + rtype('A') + RSET + RLEAVE),
    # a trailing space is refused; ALL CHARACTERS then A: SET A
    'm76-r-edge': rrun(ROPEN + rrow(0, 0) + rtype(' ') + RSET + rrow(3, 1) + rtype('A', 38) + RSET + RLIST + RLEAVE),
    # 24 characters fit, the 25th is refused; SET writes the 24-character name
    'm76-r-max': rrun(ROPEN + rrow(0, 2) + rtype('W' * 25) + RSET + RLIST + RLEAVE),
}
for _n in GROUPS['rename']:
    PLANS[_n] = RPLAN
    ARGS[_n] = RENAME_CARD


# plan-final: plan-rename with Q's 2.35:1 label shortened to 2.35 (same code, symbols and install rows; only menu text
# data differs). Q display and selection again, and one rename end to end, on the M76 default build.
FPLAN = 'm76-prov/plan-final'
GROUPS['final'] = {
    'm76-f-q-cycle': ('G', 'm75-geometry', ['R:100'] + list(M500) + MF + QTILE + turns(27, 'R:40') + QLEAVE + ['R:100'] + APEEK),
    'm76-f-q-S235': arun(QTILE + turns(-2) + QLEAVE),
    'm76-f-q-show-M235': arun(nsize6('M2.35:1') + QTILE + QLEAVE),
    'm76-f-r-street': rrun(ROPEN + rrow(0, 0) + rrow(3, 0) * 3 + rtype('800') + RSET + RLIST + TPEEK + RLEAVE + RFAV),
}
for _n in GROUPS['final']:
    PLANS[_n] = FPLAN
ARGS['m76-f-r-street'] = RENAME_CARD


# Stock 3:2 references on plan-final (L from boot; M and S chosen natively), for the crop locator
# (reports/m76_tools/crops.py) and for comparison with M75's references (m75-r-a-*).
GROUPS['ref'] = {f'm76-ref-{_l}3x2': arun(nsize6(f'{_l}3:2') if _l != 'L' else []) for _l in 'LMS'}
for _n in GROUPS['ref']:
    PLANS[_n] = FPLAN


def setup(qual, group):
    m75.setup(qual, group)


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])
