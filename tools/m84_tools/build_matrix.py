# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 (copied from M83's build_matrix.py; X100T_M84_THUMB_DEFAULT.md, X100T_M84_MEMORY.md): link every
candidate configuration and record its exact size, headroom, symbols, per-object .text and the compiler identity. Build
only; nothing runs. One process per configuration (still_effects reads its switches at import).

  state      arm | thumb (the four SIZE_OPTIMIZED management files, X100T_THUMB)
  playback   0 | 1 (X100T_PLAYBACK); RAF geometry stays off (X100T_RAF_GEOMETRY independent, opt-in)
  level      base (as shipped: -O2, -Oz on the four management files, -Os on tone_fx.c)
             oz (base, plus -Oz on the cold non-pixel files COLD below; every pixel engine keeps its level)

    python reports/m84_tools/build_matrix.py OUT_NAME [LEVEL ...]   (writes reports/m84-prov/build-matrix/OUT_NAME.json;
                                                                    levels default to base and oz)"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)

FOUR = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
# Cold code: run on menu, storage or capture-setup events, never per pixel (each file's header; Track F section 2).
COLD = ('x100t_fx_memory.c', 'x100t_shape.c', 'x100t_text_entry.c', 'x100t_playback.c', 'x100t_raf_geometry.c',
        'record_memory.c', 'setting.c')
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB')
INNER = r'''
import hashlib, json, os, re, subprocess, sys
sys.path.insert(0, sys.argv[1])
from x100t_dev import still_effects as S
level = sys.argv[2]
if level == 'oz':
    S.SIZE_OPTIMIZED = S.SIZE_OPTIMIZED | frozenset(json.loads(sys.argv[3]))
    S.THUMB_ALLOWED = S.SIZE_OPTIMIZED
real_sizeopt = S.SIZE_OPTIMIZED
code, symbols = S.build()
tool = lambda name, *a: subprocess.run([str(S.LLVM / name), *map(str, a)], check=True, capture_output=True, text=True).stdout
per = {}
for obj in sorted(S.WORK.glob('*.o')):
    for line in tool('llvm-size.exe', '-A', obj).splitlines():
        f = line.split()
        if len(f) >= 2 and f[0].startswith('.text'):
            per[obj.name] = per.get(obj.name, 0) + int(f[1])
sections = {}
for line in tool('llvm-size.exe', '-A', S.WORK / 'fx.elf').splitlines():
    f = line.split()
    if len(f) >= 3 and f[0].startswith('.'):
        sections[f[0]] = int(f[1])
thumb = sum(1 for n in symbols.thumb)
print(json.dumps(dict(image=len(code), headroom=327680 - len(code), sha256=hashlib.sha256(code).hexdigest(),
                      symbols=len(symbols), thumb_functions=thumb, sections=sections, objects=per,
                      clang=tool('clang.exe', '--version').splitlines()[0])))
'''


def build(state, playback, level):
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    env['X100T_THUMB'] = FOUR if state == 'thumb' else 'ARM'   # explicit since the M84 default switch
    env['X100T_PLAYBACK'] = '1' if playback else '0'
    r = subprocess.run([sys.executable, '-c', INNER, str(DEV / 'src'), level, json.dumps(COLD)], cwd=DEV, env=env,
                       capture_output=True, text=True)
    if r.returncode:
        return dict(error=r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def main(name, levels=('base', 'oz')):
    rows = {}
    for level in levels:
        for state in ('arm', 'thumb'):
            for playback in (0, 1):
                key = f'{state}-playback{playback}-{level}'
                rows[key] = build(state, playback, level)
                r = rows[key]
                print(key, r.get('image'), r.get('headroom'), r.get('sha256', '')[:8], r.get('error', '')[-300:], flush=True)
    out = PROV / 'build-matrix' / f'{name}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(dict(cold=COLD, four=FOUR, configurations=rows), indent=1) + '\n').encode())


if __name__ == '__main__':
    main(sys.argv[1], tuple(sys.argv[2:]) or ('base', 'oz'))
