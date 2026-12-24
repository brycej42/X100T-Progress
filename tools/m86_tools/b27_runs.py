# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 4 (X100T_M86_B27_IDENTITY.md): which development, and which encode of it, reaches the still pass, read
passively on the approved runner through m86_tools/scan_run.py with SEQ=1. M85 recorded only r0 at the encoder's begin
0x1cb57a4 and found three identical entries per JPEG; r0 is the encoder state object, and the request it serves is at
state + 0x28. This set records, for every begin and every start (0x1cb52f4), the request's words (kind, synchronized
flag, output size, plane, the developed plane's packet) and a hash of its first 0x100 bytes, plus the stock film read
0x1a02598 and the mod's arming hook, with each call's virtual tick.

Proposed default build (Thumb-2 management files, playback hooks on), camera-side scene, --face-empty for brackets,
mod effects off (the mod's pass still counts its arming), as M85's b27 runs.

  single      STILL IMAGE, one press
  singles     STILL IMAGE, three presses
  raw         FINE+RAW, one press (the RAF preview's encode)
  fsim        FILM SIMULATION BKT (DRIVE row 4) with stock's slots, one press
  identical   FILM SIMULATION BKT, slots 2 and 3 PROVIA, one press
  brackets    FILM SIMULATION BKT, two presses
  ae          AE BKT (row 2), one press
  iso         ISO BKT (row 3), one press
  wb          WHITE BALANCE BKT (row 5), one press
  dr          DYNAMIC RANGE BKT (row 6), one press
  cont        CONTINUOUS (row 1), the shutter held 1.5 s
  transition  FILM SIMULATION BKT then STILL IMAGE (DRIVE back to row 0), one press each

    python reports/m86_tools/b27_runs.py JOB [JOB ...]   (outputs reports/custom-run/m86-b27-JOB)
    python reports/m86_tools/b27_runs.py summary         (-> reports/m86-prov/b27/summary.json)"""
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m86_tools.probe import launch  # noqa: E402

FOUR = 'x100t_fx_recipes.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_profiles.c'
FLAGS = ['--native', '--media', 'reports/custom-run/build7', '--cache', '2', '--seed', '305441741', '--strength', 'off',
         '--size', 'small', '--film-scene', '1', '--face-empty', '--card-budget', '400000']
BEGIN, START, FILM_READ = '1cb57a4', '1cb52f4', '1a02598'
POINTS = [BEGIN, START, FILM_READ]


# DRIVE reopens on the current row, so leaving FILM SIMULATION BKT (row 4) takes four UPs. The first transition runs used
# drive_row(0) and pressed a second bracket (m59-experimental/m86/attempts/transition-stayed-in-bracket).
BACK_TO_STILL = 'DRIVE WAIT1 UP UP UP UP EXE_M WAIT1'


def drive_row(row):
    return 'DRIVE WAIT1 ' + 'DOWN ' * row + 'EXE_M WAIT1'


IDENTICAL = 'OPEN FILMROW DOWN EXE_M WAIT1 DOWN EXE_M UP EXE_M DOWN EXE_M UP UP EXE_M EXIT WAIT2'
RAW = 'OPEN FILMROW UP UP EXE_M DOWN DOWN EXE_M EXIT'
JOBS = {
    'single': (drive_row(0), 1, 20, []),
    'singles': (drive_row(0), 3, 20, []),
    'raw': (f'{RAW} {drive_row(0)}', 1, 30, []),
    'fsim': (drive_row(4), 1, 60, []),
    'identical': (f'{IDENTICAL} {drive_row(4)}', 1, 60, []),
    'brackets': (drive_row(4), 2, 60, []),
    'ae': (drive_row(2), 1, 60, []),
    'iso': (drive_row(3), 1, 60, []),
    'wb': (drive_row(5), 1, 60, []),
    'dr': (drive_row(6), 1, 60, []),
    'cont': (f'{drive_row(1)} BURST1.5', 1, 60, []),
    'transition': (drive_row(4), 2, 60, [BACK_TO_STILL]),
}


def log_first(setup, calls):
    """The call log starts before a held burst, whose photos would otherwise go by unlogged."""
    before, burst, held = setup.partition('BURST')
    return f'{before}{calls} {burst}{held}' if burst else f'{setup} {calls}'


def job(name):
    setup, shots, after, between_extra = JOBS[name]
    calls = 'CALLS:' + ','.join(POINTS)
    drive = f'WAIT1 {log_first(setup, calls)}'
    steps = ['WAIT1'] * (shots - 1)
    if between_extra:
        steps = [f'CALLS_STOP WAIT1 {between_extra[0]} {calls}']
    between = '|'.join(steps + ['CALLS_STOP'])
    flags = FLAGS + ['--shots', str(shots), '--after', str(after), '--drive', drive, '--between', between]
    env = dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', SCAN='1', SEQ='1')
    return name, launch('m86-b27-' + name, flags, env)


def summarize(name):
    out = DEV / 'reports/custom-run' / f'm86-b27-{name}'
    seq_path = out / 'call-sequence.json'
    if not seq_path.exists():
        return dict(missing=True)
    seq = json.loads(seq_path.read_text())
    jpgs = sorted(p.name for p in out.glob('**/*.JPG'))
    begins = [r for r in seq if r[0] == '0x' + BEGIN]
    starts = [r for r in seq if r[0] == '0x' + START]
    films = [r for r in seq if r[0] == '0x' + FILM_READ]
    shape = lambda r: (r[8].get('kind'), r[8].get('sync'), r[8].get('out_w'), r[8].get('out_h')) if len(r) > 8 else None
    begin_rows = [dict(tick=r[6], lr=r[1], **(r[8] if len(r) > 8 else {})) for r in begins]
    return dict(jpegs=jpgs, begins=len(begins), starts=len(starts), film_reads=len(films),
                begin_shapes=Counter(str(shape(r)) for r in begins),
                start_shapes=Counter(str(shape(r)) for r in starts),
                primary_planes=[r['plane'] for r in begin_rows if r.get('kind') == 1 and r.get('sync') == 1],
                primary_packets=[r['packet'][4] for r in begin_rows if r.get('kind') == 1 and r.get('sync') == 1],
                order=[(r['tick'], r.get('kind'), r.get('sync'), r.get('out_w'), r.get('plane'), r.get('sha')) for r in begin_rows])


def summary():
    result = {name: summarize(name) for name in JOBS}
    target = PROV / 'b27' / 'summary.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((json.dumps(result, indent=1) + '\n').encode())
    for name, r in result.items():
        if r.get('missing'):
            print(name, 'missing')
            continue
        print(name, len(r['jpegs']), 'JPEG; begins', r['begins'], dict(r['begin_shapes']), '; starts', r['starts'],
              '; film reads', r['film_reads'])


def main():
    args = sys.argv[1:]
    if args == ['summary']:
        summary()
        return
    with ThreadPoolExecutor(len(args)) as pool:
        for name, code in pool.map(job, args):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
