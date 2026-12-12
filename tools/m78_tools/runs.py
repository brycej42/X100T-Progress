# SPDX-License-Identifier: GPL-2.0-or-later
"""M78: experimental-emulator runs (X100T_M78_VIRTUAL_PHONE.md, X100T_M78_PC_AUTO_SAVE.md and the track reports).

    python reports/m78_tools/runs.py setup QUAL_DIR GROUP

M77's runner setup (scenes, cards, batch, NAME-build.txt) with the M78 groups. Candidate 7 is FujiMod 4ecd0dcc + P12
+ P14 (m59-experimental/m78/m78-p14.patch: the camera builder carries the virtual phone and the MT5931 capability
reply as it carries the access point); it is selected only by X100T_EXPERIMENTAL_BUILD=7. Every network value is
synthetic and exists only inside the emulator."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m77_tools import runs as m77  # noqa: E402
from m75_tools import runs as m75  # noqa: E402
from m70_tools.runs import D, OK, BACK  # noqa: E402
from m77_tools.runs import PLANS, CARDS  # noqa: E402,F401

DEV = Path(__file__).resolve().parents[2]
m75.RUN_ONE = (Path(__file__).parent / 'run-one.sh.in').read_bytes()
GROUPS, ARGS, BUILDS = m77.GROUPS, m77.ARGS, m77.BUILDS
PCSET = GROUPS['wireless2']['m77-w-pcset']          # M77's PC AUTO SAVE SETTING steps, kept before the groups are cleared
for _g in list(GROUPS):
    del GROUPS[_g]
NET77 = DEV / 'reports/m77-prov/network'
NET = DEV / 'reports/m78-prov/network'
WDEV = ['DEV:exr2-sdio']
SMART = ['R:100', 'P:playback_button', 'R:100', OK, 'R:60'] + [D, 'R:20'] * 12 + WDEV + [OK, 'R:200'] + WDEV

GROUPS['phone'] = {
    # WIRELESS COMMUNICATION with the phone (address only): does stock host its network and does the phone join?
    'm78-p-join': ('A', 'm70-tone', SMART + ['R:400'] + WDEV + ['R:400'] + WDEV + [BACK, 'R:200'] + WDEV),
    # the same with the libfuji Init Command Request on TCP 55740
    'm78-p-init': ('A', 'm70-tone', SMART + ['R:400'] + WDEV + ['R:400'] + WDEV + ['R:400'] + WDEV + [BACK, 'R:200'] + WDEV),
    # control: candidate 7 without phone or capability reply (must match build 5's m77-w-smart behavior)
    'm78-p-none': ('A', 'm70-tone', SMART + ['R:400'] + WDEV + ['R:400'] + WDEV + [BACK, 'R:200'] + WDEV),
}
GROUPS['phone2'] = {
    # as m78-p-init without the station access point (a private upstream change smartphone run attached only the phone)
    'm78-p-noap': GROUPS['phone']['m78-p-init'],
    # the phone alone, without the capability reply either
    'm78-p-bare': GROUPS['phone']['m78-p-init'],
}
GROUPS['phone'].update(GROUPS['phone2'])
for _n in GROUPS['phone']:
    BUILDS[_n] = '7'
ARGS['m78-p-noap'] = f" --capability-reply --phone {(NET / 'phone.json').as_posix()}"
ARGS['m78-p-bare'] = f" --phone {(NET / 'phone.json').as_posix()}"
ARGS['m78-p-join'] = (f" --access-point {(NET77 / 'access-point.json').as_posix()} --capability-reply"
                      f" --phone {(NET / 'phone-join.json').as_posix()}")
ARGS['m78-p-init'] = (f" --access-point {(NET77 / 'access-point.json').as_posix()} --capability-reply"
                      f" --phone {(NET / 'phone.json').as_posix()}")
ARGS['m78-p-none'] = f" --access-point {(NET77 / 'access-point.json').as_posix()}"


GROUPS['phone8'] = {
    # candidate 8: the browser-camera overlay (a private upstream change's smartphone run: stored user profile, setup done, card present,
    # MT5931 without peers, capability reply) with the phone and its Init Command Request
    'm78-p8-init': GROUPS['phone']['m78-p-init'],
    # the overlay without a phone (control)
    'm78-p8-none': GROUPS['phone']['m78-p-init'],
}
for _n in GROUPS['phone8']:
    BUILDS[_n] = '8'
ARGS['m78-p8-init'] = f" --overlay x100t-111-browser-camera --phone {(NET / 'phone.json').as_posix()}"
ARGS['m78-p8-none'] = " --overlay x100t-111-browser-camera"


# ---- Track B, PC AUTO SAVE (stock, stage A): M77's m77-w-pcset steps (PC AUTO SAVE SETTING, manual setup, the scan,
# then OK) with M77's synthetic access point and PC, on candidate 7 with the MT5931 capability reply, and without it
# (M77's supply-off, repeated on candidate 7 as the control). ----
GROUPS['pcsave'] = {'m78-b-pcset-cap': PCSET, 'm78-b-pcset-nocap': PCSET}
for _n in GROUPS['pcsave']:
    BUILDS[_n] = '7'
ARGS['m78-b-pcset-cap'] = f" --access-point {(NET77 / 'access-point-pc.json').as_posix()} --capability-reply --save-on-supply-off"
ARGS['m78-b-pcset-nocap'] = f" --access-point {(NET77 / 'access-point-pc.json').as_posix()} --save-on-supply-off"

# ---- Track F, VIGNETTE (plan-vig: plan-name2's sources plus VIGNETTE, development only). The grade is the current
# set's value 22 of the card's FXSETS.BIN; no menu row. Flat and tonal scenes, 3:2 and the 65:24 crop; OFF against
# plan-name2 (no VIGNETTE code) for byte identity. ----
VPLAN = 'm78-prov/plan-vig'
VPEEK = ['PEEK:0x5f0000:0x200']
GROUPS['vig'] = {}
for _name, _scene, _values, _aspect, _plan in (
        ('m78-v-off', 'm70-flat', {}, 0, VPLAN), ('m78-v-base', 'm70-flat', {}, 0, 'm77-prov/plan-name2'),
        ('m78-v-weak', 'm70-flat', {22: 1}, 0, VPLAN), ('m78-v-medium', 'm70-flat', {22: 2}, 0, VPLAN),
        ('m78-v-strong', 'm70-flat', {22: 3}, 0, VPLAN), ('m78-v-strong-6524', 'm70-flat', {22: 3}, 1, VPLAN),
        ('m78-v-strong-tone', 'm70-tone', {22: 3}, 0, VPLAN), ('m78-v-bad', 'm70-flat', {22: 7}, 0, VPLAN)):
    _st, _sc, _steps = m75.capture('G', [], VPEEK)
    GROUPS['vig'][_name] = (_st, _scene, _steps)
    PLANS[_name] = _plan
    CARDS[_name] = m75.fxsets(_values, _aspect)
    BUILDS[_name] = '4'


# ---- Track C: playback operations on a non-3:2 FINE+RAW shot (plan-name2, the M77 sealed plan; the 65:24 aspect from
# the card's settings file, as M75's runs set it), with 3:2 controls. Each operation is performed through native keys
# and its card result recorded; the menu opens on RAW CONVERSION for a RAW image, so CROP is two rows below and RESIZE
# three. CROP's frame is the stock default (the runner has no rear command dial to zoom); every step is a screenshot. ----
from m72_tools import runs as m72  # noqa: E402
U = 'P:selector.up::4'
PB = ['P:playback_button', 'R:150', OK, 'R:80']
GROUPS['play'] = {}
for _tag, _aspect in (('6524', 1), ('32', 0)):
    _st, _sc, _shot = m75.capture('G', m75.quality(2))
    GROUPS['play'][f'm78-c-conv-{_tag}'] = ('G', m72.conversion([])[1], m72.conversion([])[2])
    ARGS[f'm78-c-conv-{_tag}'] = m72.CONV_ARGS
    GROUPS['play'][f'm78-c-resize-{_tag}'] = (_st, _sc, _shot + PB + [D, 'R:20', D, 'R:20', D, 'R:20', OK, 'R:80', OK, 'R:80',
                                                                     OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE'])
    GROUPS['play'][f'm78-c-crop-{_tag}'] = (_st, _sc, _shot + PB + [D, 'R:20', D, 'R:20', OK, 'R:80', OK, 'R:80', OK, 'R:200',
                                                                   'UNTILJPG:2:3000', 'SAVE'])
    for _k in ('conv', 'resize', 'crop'):
        _n = f'm78-c-{_k}-{_tag}'
        PLANS[_n] = 'm77-prov/plan-name2'
        CARDS[_n] = m75.fxsets({}, _aspect)
        BUILDS[_n] = '4'


# VIGNETTE measured on flat mid and light gray (m70-flat, level 40, develops to JPEG luma 6, where 8-bit steps swamp
# the falloff: runs m78-v-*), OFF and STRONG on each, MEDIUM and WEAK on the mid gray, and OFF on the tonal scene.
SCENES78 = DEV / 'reports/m78-prov/scenes'
GROUPS['vig2'] = {}
for _name, _scene, _values, _aspect in (
        ('m78-v2-off-128', 'm78-gray128', {}, 0), ('m78-v2-weak-128', 'm78-gray128', {22: 1}, 0),
        ('m78-v2-medium-128', 'm78-gray128', {22: 2}, 0), ('m78-v2-strong-128', 'm78-gray128', {22: 3}, 0),
        ('m78-v2-off-192', 'm78-gray192', {}, 0), ('m78-v2-strong-192', 'm78-gray192', {22: 3}, 0),
        ('m78-v2-off-6524', 'm78-gray128', {}, 1), ('m78-v2-strong-6524', 'm78-gray128', {22: 3}, 1),
        ('m78-v2-off-tone', 'm70-tone', {}, 0)):
    _st, _sc, _steps = m75.capture('G', [], VPEEK)
    GROUPS['vig2'][_name] = (_st, _scene, _steps)
    PLANS[_name] = VPLAN
    CARDS[_name] = m75.fxsets(_values, _aspect)
    BUILDS[_name] = '4'


# ---- Final M78 plan (plan-m78: plan-name2's sources, VIGNETTE and the rename-unchanged rule). ----
PLAN78 = 'm78-prov/plan-m78'
DUP_CARD = f" --card-json {(DEV / 'reports/m78-prov/cards/duplicate.json').as_posix()}"
rrow, rtype, ROPEN, RLIST, RLEAVE, SAVE_SET, NEW = m77.rrow, m77.rtype, m77.ROPEN, m77.RLIST, m77.RLEAVE, m77.SAVE_SET, m77.NEW
# Duplicate-name semantics (section 8). Library keys: 1 A_STREET "STREET 400", 2 B_MIXED "Half Tone" (not renameable:
# lower case), 3 C_NONAME, 4 D_LONG (26 characters: not renameable), 5 E_DUP "STREET 400" on duplicate.json. Each on
# plan-name2 (M77) and plan-m78; SET with the recipe's own name, a changed name that another recipe holds, and NEW.
_NAMES = {
    'same': (m77.m76.RENAME_CARD, ROPEN + rrow(0, 1) + SAVE_SET + RLIST + RLEAVE),
    'same-dup': (DUP_CARD, ROPEN + rrow(0, 1) + SAVE_SET + RLIST + RLEAVE),
    'same-dup-e': (DUP_CARD, ROPEN + rrow(0, 5) + SAVE_SET + RLIST + RLEAVE),
    'change-dup': (DUP_CARD, ROPEN + rrow(0, 3) + rtype('STREET 400') + SAVE_SET + RLIST + RLEAVE),
    'new-dup': (DUP_CARD, ROPEN + NEW + rtype('STREET 400') + SAVE_SET + RLIST + RLEAVE),
    'edge-dup': (DUP_CARD, ROPEN + rrow(0, 1) + rtype(' ', 0) + SAVE_SET + RLIST + RLEAVE),
}
GROUPS['names'] = {}
for _k, (_card, _keys) in _NAMES.items():
    for _tag, _plan in (('77', 'm77-prov/plan-name2'), ('78', PLAN78)):
        _n = f'm78-n{_tag}-{_k}'
        GROUPS['names'][_n] = m77.nrun(_keys)
        PLANS[_n], ARGS[_n], BUILDS[_n] = _plan, _card, '4'

# Track C again with the menu as each frame opens it: a 65:24 FINE+RAW frame opens on ERASE (RAW CONVERSION greyed),
# a 3:2 one on RAW CONVERSION. CROP zooms in with the command dial (three steps) before OK; RAW CONVERSION on the 65:24
# frame is chosen (one up) to record its refusal.
_from_erase = {'resize': [D, 'R:20', D, 'R:20'], 'crop': [D, 'R:20']}
_from_raw = {'resize': [D, 'R:20', D, 'R:20', D, 'R:20'], 'crop': [D, 'R:20', D, 'R:20']}
_ops = {'resize': [OK, 'R:80', OK, 'R:80', OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE'],
        'crop': [OK, 'R:80'] + m77.m76.turns(3, 'R:40') + [OK, 'R:80', OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE']}
GROUPS['play2'] = {}
for _tag, _aspect, _nav in (('6524', 1, _from_erase), ('32', 0, _from_raw)):
    _st, _sc, _shot = m75.capture('G', m75.quality(2))
    for _k in ('resize', 'crop'):
        _n = f'm78-c2-{_k}-{_tag}'
        GROUPS['play2'][_n] = (_st, _sc, _shot + PB + _nav[_k] + _ops[_k])
        PLANS[_n], CARDS[_n], BUILDS[_n] = PLAN78, m75.fxsets({}, _aspect), '4'
_st, _sc, _shot = m75.capture('G', m75.quality(2))
GROUPS['play2']['m78-c2-conv-6524'] = (_st, _sc, _shot + PB + [U, 'R:30', OK, 'R:100', OK, 'R:100', BACK, 'R:60', BACK, 'R:60',
                                                              'SAVE'])
PLANS['m78-c2-conv-6524'], CARDS['m78-c2-conv-6524'], BUILDS['m78-c2-conv-6524'] = PLAN78, m75.fxsets({}, 1), '4'

# VIGNETTE on the final plan: OFF and STRONG on the mid gray, against plan-vig's bytes.
GROUPS['vig3'] = {}
for _name, _values in (('m78-v3-off-128', {}), ('m78-v3-strong-128', {22: 3})):
    _st, _sc, _steps = m75.capture('G', [], VPEEK)
    GROUPS['vig3'][_name] = (_st, 'm78-gray128', _steps)
    PLANS[_name], CARDS[_name], BUILDS[_name] = PLAN78, m75.fxsets(_values, 0), '4'


def setup(qual, group):
    """M77's setup; a group with M78 scenes looks them up beside the M78 provenance first (M75's lookup takes one
    directory, then M70's)."""
    scenes75 = m75.SCENES
    if any(scene.startswith('m78-') for _stage, scene, _steps in GROUPS[group].values()):
        assert not any(scene.startswith('m75-') for _stage, scene, _steps in GROUPS[group].values())
        m75.SCENES = SCENES78
    try:
        m77.setup(qual, group)
    finally:
        m75.SCENES = scenes75


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])
