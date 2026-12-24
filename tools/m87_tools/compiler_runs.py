# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 13 (X100T_M87_COMPILER.md): the four images photographed, experimental build 12, the same scene and settings file.

  A m86 (M86's default)   B oz (A with -Oz cold files)   C photo (M87's features without -Oz)   D photo-oz (M87's proposed default)
  every  every effect but SMOOTH SKIN, FINE, 3:2     skin  the same with SMOOTH SKIN STRONG
  wide   every's effects, ULTRAFINE, 65:24, two photos with playback, MENU and Q between them

Pass: B's files equal A's and D's equal C's, the capture time aside; the pass counters and task 27's stack use agree.

    python reports/m87_tools/compiler_runs.py write | summary    (-> reports/m87-prov/compiler/summary.json)"""
import json
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m87_tools import instruments as I  # noqa: E402
from m87_tools.conv_runs import EVERY, FX, PICTURE, Q, SCENES, STACKS, X, fxsets, words  # noqa: E402
from m86_tools.framing_matrix import sha_untimed  # noqa: E402

PLANS = {'A': 'm86', 'B': 'oz', 'C': 'photo', 'D': 'photo-oz'}
PLAY, MENU, BACK, QUICK = 'P:playback_button', 'P:menu_ok_button', 'P:disp_back_button', 'P:quick_menu_button::4'
SKIN = 23                               # FX_SMOOTH_SKIN (mod/x100t_fx_settings.h)
STEPS = {'every': ['R:100', 'SHOT', 'UNTILJPG:1:3000', 'R:200', FX, STACKS, 'SAVE'],
         'skin': ['R:100', 'SHOT', 'UNTILJPG:1:3000', 'R:200', FX, STACKS, 'SAVE'],
         # fixed waits: counting files refused while the card was busy (all four builds, kept as -pass1; -pass2 waited too little: R:n is n million instructions)
         'wide': ['R:100', 'SHOT', 'R:4000', PLAY, 'R:100', PLAY, 'R:60', MENU, 'R:50', BACK, 'R:50', QUICK, 'R:50', BACK, 'R:50',
                  'SHOT', 'R:5000', FX, STACKS, 'SAVE']}


def settings(kind):
    b = bytearray(fxsets({**EVERY, SKIN: 2} if kind == 'skin' else EVERY))
    if kind == 'wide':
        struct.pack_into('<I', b, 28, 1)            # ULTRAFINE
        struct.pack_into('<I', b, 452, 1)           # 65:24
    struct.pack_into('<I', b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def write():
    here = PROV / 'compiler'
    here.mkdir(parents=True, exist_ok=True)
    names = []
    for kind in STEPS:
        fx = here / f'{kind}-FXSETS.BIN'
        fx.write_bytes(settings(kind))
        for label, plan in PLANS.items():
            name = f'm87-oz-{label.lower()}-{kind}'
            if (Q / name).exists():
                continue
            files = dict(stage='G', apo='OFF', build='12', limit='3600 900', plan=f'm87-prov/plan-m87-{plan}', steps=' '.join(STEPS[kind]),
                         args=f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()} --save-on-supply-off')
            for k, text in files.items():
                (Q / f'{name}-{k}.txt').write_bytes(f'{text}\n'.encode())
            (SCENES / f'scene-{name}.bmp').write_bytes(PICTURE.read_bytes())
            names.append(name)
    (X / 'm87/oz.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m87/oz.txt')


def summary():
    from m87_tools.roll_runs import tasks
    task = tasks()[27]
    out = {}
    for kind in STEPS:
        for label in PLANS:
            d = Q / f'm87-oz-{label.lower()}-{kind}'
            if not (d / 'report.json').exists():
                out[f'{label} {kind}'] = dict(missing=True)
                continue
            r = json.loads((d / 'report.json').read_text())
            peek = {p['address']: p['bytes'] for p in r['peeks']}
            stacks = bytes.fromhex(peek['0xd65300'])
            out[f'{label} {kind}'] = dict(error=r.get('error'), files=[sha_untimed(p) for p in sorted(d.glob('**/DSCF*.JPG'))],
                                          counters=words(peek['0x5f0000'])[1:3], task27=I.stack_used(stacks, 0xd65300, 27, task['base'], task['size']))
        for a, b in ('AB', 'CD'):
            x, y = out[f'{a} {kind}'], out[f'{b} {kind}']
            out[f'{a}{b} {kind}'] = 'missing' if 'missing' in x or 'missing' in y else x == y and x['error'] is None and len(x['files']) == (2 if kind == 'wide' else 1)
    (PROV / 'compiler/summary.json').write_bytes((json.dumps(out, indent=1) + '\n').encode())
    for k, v in out.items():
        print(k, json.dumps(v))


if __name__ == '__main__':
    {'write': write, 'summary': summary}[sys.argv[1]]()
