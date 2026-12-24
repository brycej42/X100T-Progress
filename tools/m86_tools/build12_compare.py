# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 12 (X100T_M86_EMULATOR_QUALIFICATION.md): experimental build 12 against build 11, M85's equivalence jobs with
their exact inputs (m85-bc-b11-*, read only), data-cache timing off. The movie job is left out: it was MOTION PANORAMA
(X100T_M86_MOVIE.md).

    python reports/m86_tools/build12_compare.py write      jobs m86-bc-b12-*, list m86/bc12.txt
    python reports/m86_tools/build12_compare.py summary    -> reports/m86-prov/build12/compare.json"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402,F401  (installs the write guard)
from m86_tools.conv_runs import Q, SCENES, X  # noqa: E402

JOBS = ('stockboot', 'modboot', 'menu', 'single', 'multi', 'playback', 'rawconv', 'fsim', 'dr', 'apo2', 'switch',
        's15', 's30', 's60', 's125', 's250', 's500', 's1000')
KINDS = ('stage', 'plan', 'args', 'steps', 'apo', 'limit')


def write():
    names = []
    for job in JOBS:
        old, new = f'm85-bc-b11-{job}', f'm86-bc-b12-{job}'
        for kind in KINDS:
            source = Q / f'{old}-{kind}.txt'
            if source.exists():
                (Q / f'{new}-{kind}.txt').write_bytes(source.read_bytes())
        (Q / f'{new}-build.txt').write_bytes(b'12\n')
        shutil.copyfile(X / f'm85/scenes/scene-{old}.bmp', SCENES / f'scene-{new}.bmp')
        names.append(new)
    (X / 'm86/bc12.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names))


def read(name):
    d = Q / name
    if not (d / 'report.json').exists():
        return None
    r = json.loads((d / 'report.json').read_text())
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    return dict(outcome=json.loads((Q / f'{name}.supervisor').read_text().splitlines()[0])['outcome'], error=r.get('error'),
                photos={p.name: digest(p) for p in sorted((d / 'save0').glob('DSCF*'))} if (d / 'save0').exists() else {},
                screens=[s.get('png_sha') for s in r['steps']], steps=[s['step'] for s in r['steps']])


def difference(a, b):
    import numpy as np
    from PIL import Image
    x, y = (np.asarray(Image.open(p).convert('RGB'), np.int16) for p in (a, b))
    return dict(shape=False) if x.shape != y.shape else dict(shape=True, max=int(np.abs(x - y).max()), differing=int((np.abs(x - y).max(2) > 0).sum()))


def summary():
    out = {}
    for job in JOBS:
        a, b = read(f'm85-bc-b11-{job}'), read(f'm86-bc-b12-{job}')
        if a is None or b is None:
            out[job] = dict(missing=[n for n, v in (('11', a), ('12', b)) if v is None])
            continue
        photos = {n: 'identical' if a['photos'].get(n) == b['photos'].get(n) else
                  difference(Q / f'm85-bc-b11-{job}/save0/{n}', Q / f'm86-bc-b12-{job}/save0/{n}') if n.endswith('.JPG') else 'differs'
                  for n in sorted({*a['photos'], *b['photos']})}
        out[job] = dict(outcome=[a['outcome'], b['outcome']], error=[a['error'], b['error']], steps_equal=a['steps'] == b['steps'],
                        photos=photos, screens=len(a['screens']),
                        screens_differing=[i for i, (p, q) in enumerate(zip(a['screens'], b['screens'])) if p != q])
    (PROV / 'build12').mkdir(exist_ok=True)
    (PROV / 'build12/compare.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for job, row in out.items():
        print(job, json.dumps(row))


if __name__ == '__main__':
    summary() if sys.argv[1] == 'summary' else write()
