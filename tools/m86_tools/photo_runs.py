# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 6 (X100T_M86_DEVELOPMENT_IDENTITY.md, B-27): the per-photo film record (X100T_PHOTO_RECORD=1) against the
live-film reading it replaces. FILM BORDERS prints the film's name, so a pass that took another photo's film shows it.

  bkt-off / bkt-on   live film CLASSIC CHROME, FILM SIMULATION BKT with stock's slots (PROVIA, Velvia, ASTIA), borders on
  first-on           one PROVIA photo: the reference for a bracket's first frame
  ref-on             three single shots, PROVIA, Velvia, ASTIA, borders on (the same frame numbers 1-3)
  id-on              FILM SIMULATION BKT, slots 2 and 3 PROVIA
  two-on             two bracket presses, then STILL IMAGE
  raw-off / raw-on   FINE+RAW, three presses with the film changed between them

    python reports/m86_tools/photo_runs.py run JOB [JOB ...] [--workers N]     python reports/m86_tools/photo_runs.py summary"""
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
from m86_tools.probe import launch  # noqa: E402

sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import custom_run  # noqa: E402

BORDERS = ' '.join(custom_run.borders(1, 0))
FILM = lambda downs: 'OPEN FILMROW EXE_M ' + 'DOWN ' * downs + 'EXE_M EXIT WAIT1'
BKT, STILL = B.drive_row(4), B.drive_row(0)
JOBS = {'bkt': (f'{FILM(3)} {BORDERS} {BKT}', 1, []), 'ref': (f'{FILM(0)} {BORDERS} {STILL}', 3, ['FILM3', 'FILM1']),
        'first': (f'FILM0 {BORDERS} {STILL}', 1, []),       # PROVIA; ref's first photo keeps the media's ASTIA
        'id': (f'{B.IDENTICAL} {FILM(3)} {BORDERS} {BKT}', 1, []), 'two': (f'{FILM(3)} {BORDERS} {BKT}', 3, ['WAIT1', B.BACK_TO_STILL]),
        'raw': (f'{B.RAW} {FILM(0)} {BORDERS} {STILL}', 3, ['FILM3', 'FILM1'])}


def job(name):
    kind, record = name.rsplit('-', 1)
    setup, shots, between = JOBS[kind]
    flags = B.FLAGS + ['--shots', str(shots), '--after', '60' if 'BKT' in name or kind in ('bkt', 'id', 'two') else '30',
                       '--drive', f'WAIT1 {setup}', '--between', '|'.join(between or ['WAIT1'])]
    env = dict(X100T_THUMB=B.FOUR, X100T_PLAYBACK='1', X100T_PHOTO_RECORD='1' if record == 'on' else '0')
    return name, launch('m86-pr-' + name, flags, env)


def photos(name):
    d = DEV / 'reports/custom-run' / ('m86-pr-' + name)
    return sorted(d.glob('DSCF*.JPG'))


def summary():
    from x100t_dev.metadata_audit import maker_note
    out = {}
    pixels = lambda p: np.asarray(Image.open(p).convert('RGB'), np.int16)
    reference = photos('ref-on')
    provia = photos('first-on')
    for kind in JOBS:
        for record in ('off', 'on'):
            name, rows = f'{kind}-{record}', []
            for index, path in enumerate(photos(name)):
                data = path.read_bytes()
                row = dict(file=path.name, sha256=hashlib.sha256(data).hexdigest(), film_mode=maker_note(data).get('0x1401', [0, 0, None])[2])
                # bkt: PROVIA, Velvia, ASTIA; id: PROVIA three times; raw: ref's own order of films. A reference must have the same
                # number in its run: the border's grain differs per photo (two single ASTIA shots, ref 1 and 3, differ in 7.0 M
                # pixels, as id's frames 2 and 3 do from a PROVIA photo 1), so id has a reference for frame 1 only.
                match = {'bkt': (provia + reference[1:])[index:index + 1], 'id': provia if index == 0 else [], 'raw': reference[index:index + 1]}.get(kind)
                if match:
                    a, b = pixels(path), pixels(match[0])
                    d = np.abs(a - b)
                    row['against_reference'] = dict(max=int(d.max()), mean=round(float(d.mean()), 4), differing=int((d.max(2) > 0).sum()))
                rows.append(row)
            if rows:
                out[name] = rows
                print(name, json.dumps(rows))
    (PROV / 'b27/photo-record.json').write_text(json.dumps(out, indent=1) + '\n')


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
