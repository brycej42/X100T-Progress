# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 4 (X100T_M85_BUILD11.md): build 10 (the reference) against build 11 (openfugaku-tools 20f74bcc + B-22),
the same experimental-runner jobs on each, data-cache timing off (the default) for equivalence; then a separate
build 11 set with --data-cache-timing as a performance experiment. Jobs go to m60/qual80 as m85-bc-bNN-JOB (run them
with m59-experimental/m85/queue.sh LIMIT LIST). Stage A = stock; stage G = the proposed default's install plan
(reports/m84-prov/plan-m84-thumb-pb1: M85 leaves the default image unchanged, 306,428 B, 0dd055e5). Scene: M74's
bracket scene. Setup for captures: manual focus, f/8 (M74), the shutter speed named or 1/500 s.

  stockboot  stock boot to REC, 300 M          modboot   the same with the mod installed
  menu       the shooting menu opened, eight rows down, a page right, closed (screens recorded per step)
  single     one capture                       multi     three captures, one press each
  playback   one capture, then playback and one image back
  rawconv    RAW CONVERSION of M81's L 3:2 RAF in playback (m81-gconv-g-l32's route, without its plan-specific peeks;
             its WAITW, which returned at once there, dropped: R:100 then OK, M81's timing. Waiting longer at the
             conversion preview stops the camera, ticks frozen, build 11 reporting powered-off, on M81's own plan too
             (m59-experimental/m85/attempts/bc-rawconv-watchdog, bc-rawconv-idle, m60/qual80/m85-rc-*); a passive peek of every task stack afterwards
             (0xD65300-0xDB3B00, read once) shows which stacks the conversion used
  fsim       FILM SIMULATION BKT, one press     dr        DYNAMIC RANGE BKT, one press
  apo2       stock AUTO POWER OFF 2 MIN, idle to supply off, switch back on, playback (m81-b10-apo2)
  switch     power switch OFF and ON, playback (m81-b10-switch)
  movie      stock: DRIVE MOVIE (row 8), the shutter pressed, 300 M, pressed again
  sNNNN      one capture at 1/NNNN s, then TRACE (5 M slices to 1,500 M: ticks, DCIM, screen): JPEG completion and
             the return of live view

    python reports/m85_tools/build_compare.py write            (writes m85-bc-b10-*, m85-bc-b11-*, m85-bc-b11c-*)
    python reports/m85_tools/build_compare.py summary          (-> reports/m85-prov/build11/compare.json)

Summary per job and build: outcome, JPEG count and SHA-256, the per-step screenshot hashes and virtual ticks, and for the
shutter jobs the shutter press (the SHOT step's start), JPEG completion (the step ends once the JPEG is on the card) and
the first TRACE sample whose screen differs from the post-shot screen (live view back), in virtual ticks. Equivalence:
build 11 (cache timing off) reproduces build 10 when outcome, JPEG bytes and every screenshot hash agree."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402,F401  (installs the write guard)

X = Path('<HOME>/Documents/Fuji-X100T/m59-experimental')
Q, SCENES = X / 'm60/qual80', X / 'm85/scenes'
SCENE = X / 'm60/qual74/scene-m74-f-a-fbkt.bmp'
PLAN = 'm84-prov/plan-m84-thumb-pb1'
D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
SETUP = ['R:100', 'S:focus_mode_selector:M', 'S:aperture_ring:8']
RAF = DEV / 'reports/custom-run/m81-raf-l32'
SPEEDS = ('15', '30', '60', '125', '250', '500', '1000')


def drive(row):
    return ['P:drive_button', 'R:50'] + [D] * row + [OK, 'R:100']


def capture(speed='500'):
    return SETUP + [f'S:shutter_speed_dial:{speed}']


JOBS = {
    'stockboot': ('A', 'OFF', ['R:300', 'SAVE'], []),
    'modboot': ('G', 'OFF', ['R:300', 'SAVE'], []),
    'menu': ('G', 'OFF', ['R:100', OK, 'R:80'] + [D, 'R:20'] * 8 + ['P:selector.right::4', 'R:40', BACK, 'R:50', BACK,
                                                                     'R:80', 'SAVE'], []),
    'single': ('G', 'OFF', capture() + ['SHOT', 'UNTILJPG:1:3000', 'SAVE'], []),
    'multi': ('G', 'OFF', capture() + ['SHOT', 'UNTILJPG:1:3000', 'SHOT', 'UNTILJPG:2:3000', 'SHOT', 'UNTILJPG:3:3000',
                                       'SAVE'], []),
    'playback': ('G', 'OFF', capture() + ['SHOT', 'UNTILJPG:1:3000', 'P:playback_button', 'R:150', 'P:selector.left::4',
                                          'R:80', 'SAVE'], []),
    'rawconv': ('G', 'OFF', ['R:100', 'P:playback_button', 'R:150', OK, 'R:80', OK, 'R:200', 'P:quick_menu_button::4']
                + ['R:100', OK, 'UNTILJPG:2:900', 'PEEK:0xd65300:0x4e800', 'SAVE'],
                [f'--card-file DCIM/100_FUJI/DSCF0001.JPG={(RAF / "DSCF0001.JPG").as_posix()}',
                 f'--card-file DCIM/100_FUJI/DSCF0001.RAF={(RAF / "DSCF0001.RAF").as_posix()}']),
    'fsim': ('G', 'OFF', capture() + drive(4) + ['SHOT', 'UNTILJPG:3:3000', 'SAVE'], ['--face-results empty']),
    'dr': ('G', 'OFF', capture() + drive(6) + ['SHOT', 'UNTILJPG:3:3000', 'SAVE'], ['--face-results empty']),
    'apo2': ('A', '2MIN', ['R:100', 'P:playback_button', 'R:150', 'TRACE:20:3000', 'S:power_switch:ON', 'R:300',
                           'P:playback_button', 'R:150'], []),
    'switch': ('A', '2MIN', ['R:100', 'P:playback_button', 'R:150', 'S:power_switch:OFF', 'R:50', 'R:50',
                             'S:power_switch:ON', 'R:300', 'P:playback_button', 'R:150'], []),
    'movie': ('A', 'OFF', ['R:100'] + drive(8) + ['SHOT', 'R:300', 'SHOT', 'R:300', 'SAVE'], []),
}
JOBS.update({f's{s}': ('G', 'OFF', capture(s) + ['SHOT', 'TRACE:5:1500', 'SAVE'], []) for s in SPEEDS})
CACHE_JOBS = ('single', 'fsim', 's60', 's500', 'rawconv')


def write():
    SCENES.mkdir(parents=True, exist_ok=True)
    names = []
    sets = [('b10', '10', False, JOBS), ('b11', '11', False, JOBS), ('b11c', '11', True, CACHE_JOBS)]
    for tag, build, cache, jobs in sets:
        for job in jobs:
            stage, apo, steps, args = JOBS[job]
            name = f'm85-bc-{tag}-{job}'
            if (Q / name).exists():
                print('kept', name, '(already run)')
                continue
            files = {'stage': stage, 'apo': apo, 'build': build, 'limit': '3600 900', 'steps': ' '.join(steps),
                     'args': ' '.join([f'--sensor-scene {SCENE.as_posix()}'] + args + (['--data-cache-timing'] if cache else []))}
            if stage == 'G':
                files['plan'] = PLAN
            for kind, text in files.items():
                (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
            shutil.copyfile(SCENE, SCENES / f'scene-{name}.bmp')
            names.append(name)
    (X / 'm85/bc.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m85/bc.txt')


def one(name):
    import hashlib
    import json
    d = Q / name
    r = d / 'report.json'
    if not r.exists():
        log = X / f'm85/pbjob-{name}.out'
        return dict(outcome='no report', log=log.read_text()[-400:] if log.exists() else None)
    report = json.loads(r.read_text())
    steps = report.get('steps') or []
    failure = next((s['failure'] for s in steps if s.get('failure') not in (None, 'None')), None) or report.get('error')
    sup = Q / f'{name}.supervisor'
    if sup.exists():
        last = json.loads(sup.read_text().strip().splitlines()[-1])
        if last.get('outcome') != 'completed' and not failure:
            failure = f"supervisor {last.get('outcome')}: {last.get('watchdog')}"
    jpegs = sorted(d.rglob('*.JPG'))
    out = dict(outcome='failed' if failure else 'completed', failure=str(failure)[:300] if failure else None,
               seconds=report.get('seconds'), data_cache_timing=report.get('data_cache_timing'),
               jpegs={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in jpegs},
               screens=[s.get('png_sha') for s in steps], ticks=[int(s['ticks']) for s in steps if s.get('ticks')],
               steps=[s.get('step') for s in steps])
    for i, s in enumerate(steps):
        if s.get('step') == 'SHOT' and i:
            out['press_ticks'] = int(steps[i - 1]['ticks'])
            out['jpeg_done_ticks'] = int(s['ticks'])
            for t in report.get('traces') or []:
                first = t['samples'][0]['png_sha'] if t['samples'] else None
                back = next((x for x in t['samples'] if x.get('png_sha') != first), None)
                out['live_view_back_ticks'] = back['ticks'] if back else None
                out['trace_end_ticks'] = t['samples'][-1]['ticks'] if t['samples'] else None
            break
    return out


def summary():
    import json
    rows = {}
    for job in JOBS:
        rows[job] = {tag: one(f'm85-bc-{tag}-{job}') for tag in ('b10', 'b11', 'b11c') if tag != 'b11c' or job in CACHE_JOBS}
        a, b = rows[job]['b10'], rows[job]['b11']
        same = (a.get('outcome') == b.get('outcome') == 'completed' and a.get('jpegs') == b.get('jpegs')
                and a.get('screens') == b.get('screens'))
        rows[job]['equivalent'] = same
        rows[job]['same_jpegs'] = a.get('jpegs') == b.get('jpegs') if a.get('jpegs') is not None else None
        rows[job]['same_screens'] = a.get('screens') == b.get('screens') if a.get('screens') is not None else None
    target = PROV / 'build11' / 'compare.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(json.dumps(rows, indent=1).encode() + b'\n')
    for job, r in rows.items():
        line = [f'{job:10s}', 'EQUIVALENT' if r['equivalent'] else 'differs  ']
        for tag in ('b10', 'b11', 'b11c'):
            if tag in r:
                x = r[tag]
                line.append(f"{tag} {x.get('outcome')[:9]:9s} j{len(x.get('jpegs') or {})} {x.get('seconds')}s")
                if x.get('press_ticks'):
                    line.append(f"jpeg+{(x['jpeg_done_ticks'] - x['press_ticks']) / 1e6:.2f}M lv+"
                                f"{((x['live_view_back_ticks'] or 0) - x['press_ticks']) / 1e6 if x.get('live_view_back_ticks') else None}")
                if x.get('failure'):
                    line.append('FAIL ' + x['failure'][:90])
        print(' | '.join(line))


if __name__ == '__main__':
    {'write': write, 'summary': summary}.get((sys.argv[1:] or [''])[0], lambda: sys.exit(__doc__))()
