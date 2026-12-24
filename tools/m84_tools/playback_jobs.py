# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 section 3 (X100T_M84_PLAYBACK_DEFAULT.md): CROP of every added size and the mixed cards, as experimental-runner
jobs in m60/qual80 (run with m59-experimental/m84/run_q.sh: a cold boot from the given card files under the M80
supervisor). Stage G with one of the four M84 plans (reports/m84_tools/plans.py):

    B  plan-m84-arm-pb1    ARM image, playback hooks installed (the proposed default)
    D  plan-m84-thumb-pb1  Thumb image (the four files), playback hooks installed
    A  plan-m84-arm-pb0    ARM image, playback hooks not installed (the explicit playback-disabled configuration)
    C  plan-m84-thumb-pb0  Thumb image, playback hooks not installed

    python reports/m84_tools/playback_jobs.py crop       # m84-pb-crop-{B,D}-<size> (18 each), m84-pb-crop-A-l<r> (6),
                                                         # m84-pb-crop-C-l<r> (2); listed in m60/qual80/m84-pb-crop.txt
    python reports/m84_tools/playback_jobs.py crop2      # m84-pb-crop2-{B,D}-l<wide r> (6): longer bounds; m84-pb-crop2.txt
    python reports/m84_tools/playback_jobs.py mixed      # m84-pb-mixed{4,5}-{B,D,A}; m84-pb-mixed.txt and
                                                         # reports/m84-prov/playback/mixed-labels.json

CROP route (one source frame on the card, JPEG only, so the PLAYBACK MENU opens on ERASE and CROP is one row down):
playback, PLAYBACK MENU, CROP; three command-dial steps of zoom (one screen each); right twice and down twice (H/V
movement); right and down ten times each (the bottom-right bound); left and up sixteen times each (the top-left bound);
OK (REC OK?), OK, wait for the second JPEG, SAVE; a stock power-off (the power switch, M74's POWER_CYCLE) and a cold
boot; playback (opens on the newest frame, the CROP output), SAVE; left to the source frame, SAVE. Every step leaves a
screen (sNN.png). A job whose output directory exists is not written again."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)

RUNS = DEV / 'reports/custom-run'
Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
SCENES = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m84/scenes')
SCENE = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual78/scene-m78-c2-resize-32.bmp')
PLANS = dict(A='m84-prov/plan-m84-arm-pb0', B='m84-prov/plan-m84-arm-pb1', C='m84-prov/plan-m84-thumb-pb0',
             D='m84-prov/plan-m84-thumb-pb1')
RATIOS = ('6524', '43', '54', '176', '235', '76')
OK, BACK = 'P:menu_ok_button', 'P:disp_back_button'
D, U, R, L = 'P:selector.down::4', 'P:selector.up::4', 'P:selector.right::4', 'P:selector.left::4'
PLAY = ['R:100', 'P:playback_button', 'R:150']
POWER_CYCLE = ['S:power_switch:OFF'] * 24 + ['PO', 'R:300']
CROP_MENU = [OK, 'R:80', D, 'R:20', OK, 'R:80']
ZOOM = ['ROT:command_dial:1', 'R:40'] * 3
MOVE = [R, R, D, D]
BOUND_FAR = [R] * 10 + [D] * 10
BOUND_NEAR = [L] * 16 + [U] * 16
CROP = (PLAY + CROP_MENU + ZOOM + MOVE + BOUND_FAR + BOUND_NEAR + [OK, 'R:80', OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE']
        + POWER_CYCLE + PLAY + ['SAVE', L, 'R:80', 'SAVE'])
# The wide L sources (65:24, 17:6, 2.35:1) span 4896 columns: at three zoom steps ten presses right and sixteen left
# did not reach the side bounds (m84-pb-crop-B-l6524 screens still moving), so crop2 presses 30 right and 48 left.
WIDE = ('6524', '176', '235')
BOUND_FAR2 = [R] * 30 + [D] * 10
BOUND_NEAR2 = [L] * 48 + [U] * 16
CROP2 = (PLAY + CROP_MENU + ZOOM + MOVE + BOUND_FAR2 + BOUND_NEAR2 + [OK, 'R:80', OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE']
         + POWER_CYCLE + PLAY + ['SAVE', L, 'R:80', 'SAVE'])
# Step indices (0-based, as the runner numbers its screens) of the route's landmarks, for the measurement
LANDMARKS = dict(frame=len(PLAY) - 1, crop_screen=len(PLAY + CROP_MENU) - 1,
                 zoom=[len(PLAY + CROP_MENU) + 2 * i + 1 for i in range(3)],
                 move_start=len(PLAY + CROP_MENU + ZOOM), far_start=len(PLAY + CROP_MENU + ZOOM + MOVE),
                 near_start=len(PLAY + CROP_MENU + ZOOM + MOVE + BOUND_FAR),
                 confirm=len(PLAY + CROP_MENU + ZOOM + MOVE + BOUND_FAR + BOUND_NEAR))

# M83's mixed cards (reports/m83_tools/playback_gaps.py MIXED), the same files
CROP_OUT = Q / 'm82-pb-crop-G-l43' / 'save0' / 'DSCF0002.JPG'
MIXED = {
    'mixed4': [
        ('stock L 3:2, JPEG (M80)', RUNS / 'm80-pb-info-l32/DSCF0001.JPG', None),
        ('stock S 1:1, FINE+RAW', RUNS / 'm83-sr-s11/DSCF0001.JPG', RUNS / 'm83-sr-s11/DSCF0001.RAF'),
        ('stock M 16:9, JPEG (M82)', RUNS / 'm82-sr-m169/DSCF0001.JPG', None),
        ('RESIZE output, S 4:3 from L 4:3 (m83-rs2-l43-s)', RUNS / 'm83-rs2-l43-s/DSCF0002.JPG', None),
        ('CROP output, 2496x1664 from L 4:3 (M82 m82-pb-crop-G-l43)', CROP_OUT, None),
        ('ULTRAFINE L 3:2 (M58 m58-q-ultra-chart)', RUNS / 'm58-q-ultra-chart/DSCF0001.JPG', None),
        ('every effect, L 3:2 (M82 m82-st-every-l32)', RUNS / 'm82-st-every-l32/DSCF0001.JPG', None),
        ('added L 65:24, JPEG (M80)', RUNS / 'm80-pb-info-l6524/DSCF0001.JPG', None),
        ('added L 7:6, JPEG (M80)', RUNS / 'm80-pb-info-l76/DSCF0001.JPG', None),
        ('added S 65:24, JPEG (M80)', RUNS / 'm80-pb-info-s6524/DSCF0001.JPG', None)],
    'mixed5': [
        ('stock L 16:9, JPEG (M80)', RUNS / 'm80-pb-info-l169/DSCF0001.JPG', None),
        ('added L 4:3, FINE+RAW', RUNS / 'm83-rs2-l43-s/DSCF0001.JPG', RUNS / 'm83-rs2-l43-s/DSCF0001.RAF'),
        ('stock M 1:1, JPEG (M82)', RUNS / 'm82-sr-m11/DSCF0001.JPG', None),
        ('added M 65:24, JPEG (M80)', RUNS / 'm80-pb-info-m6524/DSCF0001.JPG', None),
        ('added L 17:6, JPEG (M80)', RUNS / 'm80-pb-info-l176/DSCF0001.JPG', None),
        ('added L 2.35:1, JPEG (M80)', RUNS / 'm80-pb-info-l235/DSCF0001.JPG', None)],
}
MENU = [OK, 'R:80', 'SAVE', BACK, 'R:60']
NEXT = [R, 'R:80']


def card(files):
    """--card-file arguments: (card name, local path) pairs."""
    return [a for name, path in files for a in ('--card-file', f'DCIM/100_FUJI/{name}={Path(path).as_posix()}')]


def write(name, stage_key, args, steps, names):
    if not name.startswith('m84-'):
        raise SystemExit('M84 jobs are named m84-*')
    if (Q / name).exists():
        print('kept', name, '(already run)')
        return
    (Q / f'{name}-stage.txt').write_bytes(b'G\n')
    (Q / f'{name}-plan.txt').write_bytes((PLANS[stage_key] + '\n').encode())
    (Q / f'{name}-args.txt').write_bytes((' '.join(['--sensor-scene', SCENE.as_posix(), *args]) + '\n').encode())
    (Q / f'{name}-steps.txt').write_bytes((' '.join(steps) + '\n').encode())
    (Q / f'{name}-build.txt').write_bytes(b'4\n')
    (Q / f'{name}-apo.txt').write_bytes(b'OFF\n')
    (Q / f'{name}-limit.txt').write_bytes(b'3600 900\n')
    (SCENES / f'scene-{name}.bmp').write_bytes(SCENE.read_bytes())
    names.append(name)


def crop2_jobs():
    names = []
    for key in 'BD':
        for ratio in WIDE:
            source = RUNS / f'm80-pb-info-l{ratio}' / 'DSCF0001.JPG'
            write(f'm84-pb-crop2-{key}-l{ratio}', key, card([('DSCF0001.JPG', source)]), CROP2, names)
    (Q / 'm84-pb-crop2.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs in', Q / 'm84-pb-crop2.txt')


def crop_jobs():
    names = []
    for key in 'BD':
        for size in 'lms':
            for ratio in RATIOS:
                source = RUNS / f'm80-pb-info-{size}{ratio}' / 'DSCF0001.JPG'
                write(f'm84-pb-crop-{key}-{size}{ratio}', key, card([('DSCF0001.JPG', source)]), CROP, names)
    for key, ratios in (('A', RATIOS), ('C', ('6524', '76'))):
        for ratio in ratios:
            source = RUNS / f'm80-pb-info-l{ratio}' / 'DSCF0001.JPG'
            write(f'm84-pb-crop-{key}-l{ratio}', key, card([('DSCF0001.JPG', source)]), CROP, names)
    (Q / 'm84-pb-crop.txt').write_bytes(('\n'.join(names) + '\n').encode())
    (PROV / 'playback').mkdir(parents=True, exist_ok=True)
    (PROV / 'playback' / 'crop-route.json').write_bytes(json.dumps(dict(steps=CROP, landmarks=LANDMARKS), indent=1).encode() + b'\n')
    print(len(names), 'jobs in', Q / 'm84-pb-crop.txt')


def mixed_job(entries):
    """Card arguments, steps and SAVE labels for one mixed card (M83's mixed_job): every frame shown with its PLAYBACK
    MENU, a stock power-off and cold boot, then every frame again."""
    files = []
    for i, (label, jpg, raf) in enumerate(entries, 1):
        files.append((f'DSCF{i:04d}.JPG', jpg))
        if raf:
            files.append((f'DSCF{i:04d}.RAF', raf))
    total = sum(Path(p).stat().st_size for _, p in files)
    if total > 64 * 1024 * 1024:
        raise SystemExit(f'card files {total} B exceed the 64 MiB merge bound')
    n = len(entries)
    order = [n] + list(range(1, n))
    steps = PLAY + ['SAVE'] + MENU
    lab = [('before', order[0], 'frame'), ('before', order[0], 'menu')]
    for f in order[1:]:
        steps += NEXT + ['SAVE'] + MENU
        lab += [('before', f, 'frame'), ('before', f, 'menu')]
    after = [n - 1, n] + list(range(1, n - 1))
    steps += POWER_CYCLE + PLAY + ['SAVE']
    lab.append(('after', after[0], 'frame'))
    for f in after[1:]:
        steps += NEXT + ['SAVE']
        lab.append(('after', f, 'frame'))
    labels = dict(bytes=total, frames={f'DSCF{i:04d}': dict(label=label, jpg=str(jpg), raf=str(raf) if raf else None)
                                       for i, (label, jpg, raf) in enumerate(entries, 1)},
                  saves=[dict(phase=p, frame=f'DSCF{f:04d}', view=v) for p, f, v in lab])
    return card(files), steps, labels


def mixed_jobs():
    names, labels = [], {}
    for key, entries in MIXED.items():
        args, steps, labels[key] = mixed_job(entries)
        for stage_key in 'BDA':
            write(f'm84-pb-{key}-{stage_key}', stage_key, args, steps, names)
    (Q / 'm84-pb-mixed.txt').write_bytes(('\n'.join(names) + '\n').encode())
    (PROV / 'playback').mkdir(parents=True, exist_ok=True)
    (PROV / 'playback' / 'mixed-labels.json').write_bytes(json.dumps(labels, indent=1).encode() + b'\n')
    print(len(names), 'jobs in', Q / 'm84-pb-mixed.txt')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('crop', 'crop2', 'mixed'))
    args = parser.parse_args()
    SCENES.mkdir(parents=True, exist_ok=True)
    dict(crop=crop_jobs, crop2=crop2_jobs, mixed=mixed_jobs)[args.stage]()


if __name__ == '__main__':
    main()
