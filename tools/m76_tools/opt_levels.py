# SPDX-License-Identifier: GPL-2.0-or-later
"""M76 Track D: per-translation-unit code size at -O2, -Os and -Oz, compiled with still_effects.build's exact flags and
defines (measurement only; nothing is linked or installed). Sizes are the object's .text*, .rodata* and .data*
sections from llvm-size -A.

Usage: python reports/m76_tools/opt_levels.py OUT.json
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import still_effects as se, film_assets  # noqa: E402

LLVM = se.LLVM
MOD = ['x100t_fx_memory.c', 'x100t_fx_directory.c', 'x100t_fx_profiles.c', 'x100t_fx_recipes.c', 'x100t_fx_settings.c',
       'x100t_clarity.c', 'x100t_light_leaks.c', 'x100t_film_borders.c', 'x100t_date_stamp.c', 'x100t_negative.c',
       'x100t_mono_color.c', 'x100t_tone.c', 'x100t_still_effects.c', 'x100t_shape.c']


def sizes(obj):
    out = subprocess.run([str(LLVM / 'llvm-size.exe'), '-A', str(obj)], check=True, capture_output=True, text=True).stdout
    total = {'text': 0, 'rodata': 0, 'data': 0}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            for k in total:
                if parts[0].startswith('.' + k):
                    total[k] += int(parts[1])
    return total


def main(out):
    chrome, grain, halo = se.TAYLOR / 'color-chrome', se.TAYLOR / 'grain', DEV / 'adapted/x100t/halation'
    lease = DEV / 'adapted/jake/record-memory'
    flags = ['--target=armv7r-none-eabi', '-mcpu=cortex-r4', '-marm', '-mfloat-abi=soft', '-O2', '-fno-strict-aliasing',
             '-ffreestanding', '-fno-builtin', '-Wno-int-to-pointer-cast', '-Wno-pointer-to-int-cast', '-I', chrome / 'include',
             '-I', grain / 'include', '-I', grain, '-I', halo / 'include', '-I', lease / 'include', '-I',
             DEV / 'adapted/x100t/shim', '-I', DEV / 'mod', '-I', se.ROOT / 'decomp/mods/lib/settings/generated',
             f'-DFILM_CARDS={film_assets.CARD_COUNT}']
    result = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name in MOD:
            row = {}
            for level in ('-O2', '-Os', '-Oz'):
                obj = Path(tmp) / (name + level + '.o')
                subprocess.run([str(LLVM / 'clang.exe'), *map(str, flags), level, '-c', str(DEV / 'mod' / name), '-o', str(obj)],
                               check=True, capture_output=True, text=True)
                row[level] = sizes(obj)
            row['built_with'] = '-Os' if name in se.SIZE_OPTIMIZED else '-O2'
            result[name] = row
            print(name, row['built_with'], {k: sum(v.values()) for k, v in row.items() if k != 'built_with'})
    Path(out).write_text(json.dumps(result, indent=1))


main(sys.argv[1])
