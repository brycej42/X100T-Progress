# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 20 (X100T_M87_RESOURCE_LEDGER.md): the mod image built (compiled and linked only, no emulator) for each feature alone on
M86's default, each with -Oz too, and for the combined images. Same build() as every plan.   -> reports/m87-prov/sizes.json"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m87_tools.plans import CLEAN, CONFIGS, FOUR, ON  # noqa: E402

CODE = """
import json, sys
from pathlib import Path
from x100t_dev import still_effects as S
S.WORK = Path(sys.argv[1])
code, symbols = S.build()
layout = json.loads((S.WORK / 'layout.json').read_text())
print(json.dumps(dict(bytes=len(code), layout={k: layout[k] for k in ('sections', 'state_bss') if k in layout}, objects=layout.get('objects'))))
"""
ALONE = ('PHONE_COPY', 'FAVORITE_GUARD', 'RAW_VIGNETTE', 'CUSTOM_BKT', 'SLOT_NAMES', 'FILM_ROLL', 'FRAMING_STYLE')
JOBS = {'m86': CONFIGS['m86'], 'oz': CONFIGS['oz'], **{name: ON(name) for name in ALONE}, **{name + ' -Oz': ON(name, 'OZ_COLD') for name in ALONE},
        **{name: CONFIGS[name] for name in ('photo', 'photo-oz', 'all', 'all-oz')}, 'default + FILM_ROLL': ON(*ALONE[:5], 'OZ_COLD', 'FILM_ROLL'),
        'default + FRAMING_STYLE': ON(*ALONE[:5], 'OZ_COLD', 'FRAMING_STYLE')}


def size(item):
    name, switches = item
    env = {k: v for k, v in os.environ.items() if k not in CLEAN}
    env.update(dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', X100T_FRAMING='1', X100T_PLAYBACK_ICONS='1', X100T_PHOTO_RECORD='1'), **switches)
    with tempfile.TemporaryDirectory() as work:
        r = subprocess.run([sys.executable, '-c', CODE, work], cwd=DEV, env=env, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'{name}: {r.stderr[-600:]}')
    return name, json.loads(r.stdout.splitlines()[-1])


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as pool:
        out = dict(pool.map(size, JOBS.items()))
    (PROV / 'sizes.json').write_bytes((json.dumps(out, indent=1) + '\n').encode())
    for name, row in out.items():
        print(f"{name:28s} {row['bytes']:8d} {row['bytes'] - out['m86']['bytes']:+6d}  free {327680 - row['bytes']}")
