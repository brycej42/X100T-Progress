# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track C (X100T_M82_SMOOTH_SKIN.md): reconcile SMOOTH SKIN's linked cost. Build the default image and the
X100T_SMOOTH_SKIN_LEVEL=2 image, and attribute the difference per object and section (llvm-size -A), so the measured
growth is split into the engine (smooth_skin.c), its row kernel (smooth_skin_row.S), the still-pass glue and alignment.

    python reports/m82_tools/skin_size.py OUT.json"""
import json
import os
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))


def measure(level):
    if level:
        os.environ['X100T_SMOOTH_SKIN_LEVEL'] = str(level)
    else:
        os.environ.pop('X100T_SMOOTH_SKIN_LEVEL', None)
    import importlib
    from x100t_dev import still_effects as S
    S = importlib.reload(S)
    code, symbols = S.build()
    per = {}
    for obj in sorted(S.WORK.glob('*.o')):
        out = subprocess.run([str(S.LLVM / 'llvm-size.exe'), '-A', str(obj)], capture_output=True, text=True).stdout
        sizes = {}
        for line in out.splitlines():
            f = line.split()
            if len(f) >= 2 and f[0].startswith(('.text', '.rodata', '.data')) and f[1].isdigit():
                key = f[0].split('.')[1]
                sizes[key] = sizes.get(key, 0) + int(f[1])
        per[obj.name] = sizes
    return len(code), per


def main(out):
    base, a = measure(0)
    skin, b = measure(2)
    rows = []
    for name in sorted(set(a) | set(b)):
        for section in ('text', 'rodata', 'data'):
            delta = b.get(name, {}).get(section, 0) - a.get(name, {}).get(section, 0)
            if delta:
                rows.append(dict(object=name, section=section, before=a.get(name, {}).get(section, 0), after=b.get(name, {}).get(section, 0), delta=delta))
    attributed = sum(r['delta'] for r in rows)
    result = dict(default=base, skin=skin, image_delta=skin - base, attributed=attributed, alignment=skin - base - attributed, rows=rows)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
