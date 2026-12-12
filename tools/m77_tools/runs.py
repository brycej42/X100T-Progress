# SPDX-License-Identifier: GPL-2.0-or-later
"""M77: experimental-emulator runs (X100T_M77_EXPERIMENTAL_EMULATOR.md, X100T_M77_RECIPE_INTEGRATION.md).

    python reports/m77_tools/runs.py setup QUAL_DIR GROUP

Built on M76's runner setup (scenes, cards, batch); every run also names its experimental build (NAME-build.txt:
4, the default, or 5). Groups:
  qual  stock qualification (stage A, no mod) of build 5 against build 4: the same steps on each, compared file by
        file (reports/m76_tools/pair_compare.py);
  name  naming at creation on the M77 build (plan-name), on build 4 (the qualified pairing), and its key runs again on
        build 5 (opt-in only)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m76_tools import runs as m76  # noqa: E402
from m75_tools import runs as m75  # noqa: E402
from m74_tools import runs as m74  # noqa: E402
from m72_tools import runs as m72  # noqa: E402
from m70_tools.runs import M500, D, OK, BACK  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
m75.RUN_ONE = (Path(__file__).parent / 'run-one.sh.in').read_bytes()
GROUPS, PLANS, ARGS, CARDS = m75.GROUPS, m75.PLANS, m75.ARGS, m75.CARDS
for _g in list(GROUPS):
    del GROUPS[_g]
BUILDS = {}

# ---- stock qualification: (name, (stage, scene, steps), extra args), each on build 4 and build 5 ----
SHOT1 = ['SHOT', 'R:100', 'SAVE']
_STOCK = {
    'boot': ('A', 'm70-tone', ['R:100', 'R:100']),
    'menu': ('A', 'm75-geometry', ['R:100', OK, 'R:50'] + [D, 'R:20'] * 8 + [BACK, 'R:30']),
    'q': ('A', 'm75-geometry', ['R:100'] + m76.QTILE + m76.QLEAVE),
    'dial': ('A', 'm75-geometry', ['R:100'] + m76.QTILE + m76.turns(3, 'R:40') + m76.QLEAVE + ['R:60'] + m76.QTILE + m76.QLEAVE),
    'jpeg': m74.capture('A', [], m74.SHOOT, 1),
    'rawjpeg': m75.capture('A', m75.quality(2)),
    'raw': m75.capture('A', m75.quality(4)),
    'play': (lambda s: (s[0], s[1], s[2] + m75.PLAYBACK))(m75.capture('A', [])),
    'persist': m74.shot('A', 'm70-tone', m72.stock_tab2(3, 1), between=m74.POWER_CYCLE),
    'cl': m74.capture('A', m74.drive(1), m74.HOLD, 2),
    'ch': m74.capture('A', m74.drive(1, right=1), m74.HOLD, 2),
    'fbkt': m74.capture('A', m74.drive(4), m74.SHOOT, 3),
}
_STOCK_ARGS = {'fbkt': m74.FACE}
GROUPS['qual'] = {}
for _k, _spec in _STOCK.items():
    for _b in ('4', '5'):
        _n = f'm77-s-{_k}-b{_b}'
        GROUPS['qual'][_n] = _spec
        BUILDS[_n] = _b
        if _k in _STOCK_ARGS:
            ARGS[_n] = _STOCK_ARGS[_k]
# RAW CONVERSION from playback (M68's harness via M72), stock (stage A): the FINE+RAW shot developed AS SHOT and stored
_conv = m72.conversion([])
for _b in ('4', '5'):
    _n = f'm77-s-conv-b{_b}'
    GROUPS['qual'][_n] = ('A', _conv[1], _conv[2])
    BUILDS[_n] = _b
    ARGS[_n] = m72.CONV_ARGS

# ---- naming at creation (plan-name; card m76-prov/cards/rename.json: A_STREET "STREET 400", B_MIXED "Half Tone",
# C_NONAME without a name, D_LONG with 26 characters). NAME RECIPE is SHOOTING MENU 6's row 10 as RENAME RECIPE was;
# its RECIPE list now opens with NEW RECIPE (key 0), the library's rows follow (keys 1-4). ----
NPLAN = 'm77-prov/plan-name'
rrow, rtype, ROPEN, RLIST, RLEAVE, RFAV = m76.rrow, m76.rtype, m76.ROPEN, m76.RLIST, m76.RLEAVE, m76.RFAV
SAVE_SET = m76.rrow(4, 0, 'R:400') + [m76.UPDATE_PEEK]          # SET; the save runs at the next settings tick
NEW = rrow(0, 0)


def nrun(keys):
    return m76.rrun(keys)


GROUPS['name'] = {
    # NEW RECIPE, NIGHT 1, SET: a new REC00001.JSN titled NIGHT 1 with the current settings; listed; nothing else changed
    'm77-n-new': nrun(ROPEN + NEW + rtype('NIGHT 1') + SAVE_SET + RLIST + RLEAVE),
    # NEW RECIPE with a name the library already has (STREET 400): refused, no file
    'm77-n-dup': nrun(ROPEN + NEW + rtype('STREET 400') + SAVE_SET + RLIST + RLEAVE),
    # NEW RECIPE, typed, then BACK without SET: no file
    'm77-n-cancel': nrun(ROPEN + NEW + rtype('KEEP') + RLEAVE + ['R:60'] + ROPEN + RLIST + RLEAVE),
    # NEW RECIPE, SET with no text: refused
    'm77-n-empty': nrun(ROPEN + NEW + SAVE_SET + RLEAVE),
    # 24 characters fit, the 25th is refused (never truncated after entry); SET saves the 24-character name
    'm77-n-max': nrun(ROPEN + NEW + rtype('W' * 25) + SAVE_SET + RLIST + RLEAVE),
    # two saves: NIGHT 1 (REC00001), NIGHT 1 again refused, NIGHT 2 (REC00002)
    # (m77-n-twice, kept: its second and third names were mistyped by the key script, and the third save exposed the M50
    # numbering bug fixed in plan-name2)
    'm77-n-twice': nrun(ROPEN + NEW + rtype('NIGHT 1') + SAVE_SET + NEW + rrow(3, 0) + rtype('2', 38) + SAVE_SET
                        + NEW + rrow(3, 1) + rtype('NIGHT 2') + SAVE_SET + RLIST + RLEAVE),
    # rename C_NONAME (key 3) to an existing name: refused, nothing written
    'm77-n-rename-dup': nrun(ROPEN + rrow(0, 3) + rtype('STREET 400') + SAVE_SET + RLEAVE),
    # M76's rename again, its recipe one key lower: STREET 400 -> STREET 800, C1's label follows
    'm77-n-street': nrun(ROPEN + rrow(0, 1) + rrow(3, 0) * 3 + rtype('800') + SAVE_SET + RLIST + m76.TPEEK + RLEAVE + RFAV),
}
for _n in list(GROUPS['name']):
    PLANS[_n] = NPLAN
    ARGS[_n] = m76.RENAME_CARD
    BUILDS[_n] = '4'
for _n in ('m77-n-new', 'm77-n-dup', 'm77-n-street'):
    _b5 = _n.replace('m77-n-', 'm77-n5-')
    GROUPS['name'][_b5] = GROUPS['name'][_n]
    PLANS[_b5], ARGS[_b5], BUILDS[_b5] = NPLAN, m76.RENAME_CARD, '5'


def setup(qual, group):
    m75.setup(qual, group)
    for name in GROUPS[group]:
        (Path(qual) / f'{name}-build.txt').write_bytes(BUILDS.get(name, '4').encode() + b'\n')



# ---- eye sensor and wireless on build 5 (stock, stage A). Synthetic network only: the access point exists inside
# the emulator; local_port is a loopback port the emulator itself binds (no external transmission). ----
NET = DEV / 'reports/m77-prov/network'
VIEW = ['P:view_mode_button', 'R:100']
GROUPS['wireless'] = {
    # EYE SENSOR (default): LCD, eye -> finder, eye away -> LCD; then VIEW MODE presses with the eye cycled each time
    'm77-w-eye': ('A', 'm70-tone', ['R:100', 'EYE:1', 'R:100', 'EYE:0', 'R:100'] + VIEW + ['EYE:1', 'R:100', 'EYE:0', 'R:100']
                  + VIEW + ['EYE:1', 'R:100', 'EYE:0', 'R:100'] + VIEW + ['EYE:1', 'R:100', 'EYE:0', 'R:100']),
    # the same without any eye input (control: only VIEW MODE)
    'm77-w-eye-none': ('A', 'm70-tone', ['R:100', 'R:100', 'R:100'] + VIEW + ['R:200'] + VIEW + ['R:200'] + VIEW + ['R:200']),
    # PLAYBACK MENU rows listed (WIRELESS COMMUNICATION, PC AUTO SAVE locations)
    'm77-w-pbmenu': ('A', 'm70-tone', ['R:100', 'P:playback_button', 'R:100', OK, 'R:60'] + [D, 'R:20'] * 16 + [BACK, 'R:40', 'DEV:mt5931']),
    # SET-UP / CONNECTION SETTING rows listed (PC AUTO SAVE SETTING)
    'm77-w-setup': ('A', 'm70-tone', ['R:100', OK, 'R:50', 'P:selector.left::4'] + [D, 'R:20'] * 12 + [BACK, 'R:30']),
}
for _n in GROUPS['wireless']:
    BUILDS[_n] = '5'
ARGS['m77-w-pbmenu'] = f" --access-point {(NET / 'access-point.json').as_posix()}"



# Wireless with the synthetic access point (build 5, stock). PLAYBACK MENU (m77-w-pbmenu): opened on ERASE, 12 downs reach
# WIRELESS COMMUNICATION (PLAYBACK 3; PC AUTO SAVE below it, greyed until a PC is registered). SET-UP 3 (m77-w-setup):
# row 2 PC AUTO SAVE SETTING.
WDEV = ['DEV:exr2-sdio']
GROUPS['wireless2'] = {
    # WIRELESS COMMUNICATION started; stock waits for the smartphone (no phone on the open_camera path)
    'm77-w-smart': ('A', 'm70-tone', ['R:100', 'P:playback_button', 'R:100', OK, 'R:60'] + [D, 'R:20'] * 12 + WDEV +
                    [OK, 'R:200'] + WDEV + ['R:400', 'R:400'] + WDEV + [BACK, 'R:200'] + WDEV),
    # PC AUTO SAVE SETTING: its choices, then the second (manual setup) and what the scan lists
    'm77-w-pcset': ('A', 'm70-tone', ['R:100', OK, 'R:50', 'P:selector.left::4'] + [D, 'R:20'] * 7 + ['P:selector.right::4', 'R:30', D, 'R:20', D, 'R:20', OK, 'R:80'] + WDEV +
                    [D, 'R:30', OK, 'R:400'] + WDEV + ['R:400'] + WDEV + [OK, 'R:200'] + WDEV + [BACK, 'R:60', BACK, 'R:60', BACK, 'R:60']),
}
for _n in GROUPS['wireless2']:
    BUILDS[_n] = '5'
    ARGS[_n] = f" --access-point {(NET / 'access-point-pc.json').as_posix()}"



# plan-name2: plan-name with the M77 numbering fix (fx_recipe_save_prepare uses next_number). NEW RECIPE opens with an
# empty text; CHARACTER's list opens on the last character chosen ('1', index 27, after NIGHT 1).
N2PLAN = 'm77-prov/plan-name2'
GROUPS['name2'] = {
    # NIGHT 1 (REC00001), NIGHT 1 again refused as a duplicate, NIGHT 2 (REC00002): two saves in one session
    'm77-n2-twice': nrun(ROPEN + NEW + rtype('NIGHT 1') + SAVE_SET + NEW + rtype('NIGHT 1', 27) + SAVE_SET
                         + NEW + rtype('NIGHT 2', 27) + SAVE_SET + RLIST + RLEAVE),
    'm77-n2-new': GROUPS['name']['m77-n-new'],
    'm77-n2-dup': GROUPS['name']['m77-n-dup'],
    'm77-n2-street': GROUPS['name']['m77-n-street'],
    'm77-n2-max': GROUPS['name']['m77-n-max'],
    'm77-n2-cancel': GROUPS['name']['m77-n-cancel'],
    'm77-n2-empty': GROUPS['name']['m77-n-empty'],
    'm77-n2-rename-dup': GROUPS['name']['m77-n-rename-dup'],
}
for _n in list(GROUPS['name2']):
    PLANS[_n], ARGS[_n], BUILDS[_n] = N2PLAN, m76.RENAME_CARD, '4'
for _n in ('m77-n2-twice', 'm77-n2-new', 'm77-n2-street'):
    _b5 = _n.replace('m77-n2-', 'm77-n25-')
    GROUPS['name2'][_b5] = GROUPS['name2'][_n]
    PLANS[_b5], ARGS[_b5], BUILDS[_b5] = N2PLAN, m76.RENAME_CARD, '5'


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])
