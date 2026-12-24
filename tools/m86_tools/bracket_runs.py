# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 8 (X100T_M86_CUSTOM_SETTINGS_BKT.md): CUSTOM SETTINGS BKT (X100T_PHOTO_RECORD=1 X100T_CUSTOM_BKT=1) against single
shots of the same three custom settings, approved runner, native keys, one unchanging scene.

Setup, the same in every job (each step changes the live settings, then EDIT/SAVE CUSTOM SETTING stores them):
  C1  ASTIA (film 1), COLOR +2, effect set 1        C2  Velvia (film 3), SHARPNESS +1 and NOISE REDUCTION -1 too, effect set 2
  C3  added film 14, HIGHLIGHT -2 and SHADOW -1 too, effect set 3      live  PROVIA (film 0), effects off
  (the first runs named film 2, which does not exist, and stopped: m59-experimental/m86/attempts/bracket-no-film-2)
  set    two bracket presses (photos 1-6; its STILL step stays on the bracket row, b27_runs.BACK_TO_STILL)
  leave  one bracket press, then STILL IMAGE and a single shot (photos 1-4)
  ref    SELECT CUSTOM SETTING C1, C2, C3, a single shot each (photos 1-3)
  live   one single shot of the live settings (photo 1: what photo 4 of `set` must equal)
  stock  the same press with the bracket switched off in the image (stock's PROVIA, Velvia, ASTIA frames)

    python reports/m86_tools/bracket_runs.py run JOB [JOB ...] [--workers N]     python reports/m86_tools/bracket_runs.py summary"""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools import b27_runs as B  # noqa: E402
from m86_tools.b27_stage import MENU2  # noqa: E402
from m86_tools.probe import launch  # noqa: E402

sys.path.insert(0, str(DEV / 'src'))
from x100t_dev.custom_run import effects, save, select, text  # noqa: E402

# roughness, size, halation strength, halation color, Color Chrome, FX BLUE; clarity stays 0 (custom_run.SLOTS' order)
SETS = ((2, 1, 0, 0, 0, 0), (0, 0, 0, 0, 2, 2), (1, 0, 0, 0, 1, 0))
SETUP = ' '.join(['FILM1', MENU2(1, 'UP UP'), text(effects(SETS[0])), text(save(1)), 'WAIT2',
                  'FILM3', MENU2(2, 'UP'), MENU2(5, 'DOWN'), text(effects(SETS[1])), text(save(2)), 'WAIT2',
                  'FILM14', MENU2(3, 'DOWN DOWN DOWN DOWN'), MENU2(4, 'DOWN DOWN'), text(effects(SETS[2])), text(save(3)), 'WAIT2',
                  'FILM0', text(effects((0,) * 6)), 'WAIT1'])
BKT, STILL = B.drive_row(4), B.drive_row(0)
JOBS = {'set': (f'{SETUP} {BKT}', 2, 60, [STILL], True), 'leave': (f'{SETUP} {BKT}', 2, 60, [B.BACK_TO_STILL], True), 'stock': (f'{SETUP} {BKT}', 2, 60, [STILL], False),
        'ref': (f'{SETUP} {STILL} {text(select(1))} WAIT1', 3, 30, [text(select(2)) + ' WAIT1', text(select(3)) + ' WAIT1'], False),
        'live': (f'{SETUP} {STILL}', 1, 30, [], False)}
RUNS = DEV / 'reports/custom-run'


def job(name):
    drive, shots, after, between, bracket = JOBS[name]
    flags = B.FLAGS + ['--shots', str(shots), '--after', str(after), '--drive', f'WAIT1 {drive}', '--between', '|'.join(between or ['WAIT1'])]
    env = dict(X100T_THUMB=B.FOUR, X100T_PLAYBACK='1', X100T_PHOTO_RECORD='1')
    if bracket:
        env['X100T_CUSTOM_BKT'] = '1'
    return name, launch('m86-cb-' + name, flags, env)


def photos(name):
    return sorted((RUNS / f'm86-cb-{name}').glob('DSCF*.JPG'))


def summary():
    from x100t_dev.metadata_audit import maker_note
    pixels = lambda p: np.asarray(Image.open(p).convert('RGB'), np.int16)
    out = {}
    for name in JOBS:
        out[name] = []
        for p in photos(name):
            note = maker_note(p.read_bytes())
            out[name].append(dict(file=p.name, bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                                  maker={k: note[k][2] for k in ('0x1001', '0x1003', '0x100e', '0x1040', '0x1041', '0x1401') if k in note}))
    pairs = [(('set', i), ('ref', i)) for i in range(3)] + [(('set', i + 3), ('set', i)) for i in range(3)] + [(('leave', 3), ('live', 0))]
    out['compare'] = []
    for (a, i), (b, j) in pairs:
        pa, pb = photos(a), photos(b)
        if i < len(pa) and j < len(pb):
            signed = pixels(pa[i]) - pixels(pb[j])
            d, luma = np.abs(signed), signed.mean(2)
            flat = luma[400:1400, 200:4600]
            out['compare'].append(dict(a=f'{a} {i + 1}', b=f'{b} {j + 1}', max=int(d.max()), mean=round(float(d.mean()), 4), signed_mean=round(float(luma.mean()), 4),
                                       neighbor=round(float(np.corrcoef(flat[:, :-1].ravel(), flat[:, 1:].ravel())[0, 1]), 3) if d.any() else None,
                                       differing=int((d.max(2) > 0).sum()), files_equal=pa[i].read_bytes() == pb[j].read_bytes(),
                                       maker_equal=out[a][i]['maker'] == out[b][j]['maker']))
    (PROV / 'bracket').mkdir(exist_ok=True)
    (PROV / 'bracket/summary.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    for k, rows in out.items():
        for r in rows:
            print(k, json.dumps(r))


if __name__ == '__main__':
    if sys.argv[1] == 'summary':
        summary()
    else:
        names, workers = sys.argv[2:], 1
        if '--workers' in names:
            i = names.index('--workers')
            workers = int(names[i + 1])
            names = names[:i]
        with ThreadPoolExecutor(workers) as pool:
            for name, code in pool.map(job, names):
                print(name, code, flush=True)
