# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track B (X100T_M83_NATIVE_PLAYBACK.md): playback boundaries M82 left unexercised, as experimental-runner jobs in
m60/qual80 (m59-experimental/m83/run-one.sh, a copy of qual80's: a cold boot from the given card files under the M80 supervisor). Stage G installs the M83
playback hook plan (reports/m83-prov/plan-m83-pb: the frozen source with X100T_PLAYBACK=1); stage A is stock with
nothing installed, the control.

    python reports/m83_tools/playback_jobs.py shots [--workers N]   # stock FINE+RAW at S 16:9 and S 1:1 (m83-sr-*)
    python reports/m83_tools/playback_jobs.py write                 # writes the jobs and m60/qual80/m83-pb.txt
    python reports/m83_tools/playback_jobs.py write2                # m83-pb-mixed2-{G,A}, listed in m60/qual80/m83-pb2.txt

Jobs:
  m83-src-{q,r}-s{169,11}     stock RAW CONVERSION of the S 16:9 / S 1:1 captures (Q settings screen; REFLECT)
  m83-pb-mixed-{G,A}          13 files: stock L 3:2, L 16:9, M 16:9, M 1:1, S 3:2, the six added ratios at L, and
                              65:24 at M and S; DISP info, then each frame with a screen (SAVE) per frame
  m83-pb-mixed2-{G,A}         the same card without the DISP press: on this runner DISP/BACK in playback leaves no
                              active scanout ("no active scanout output presents configured graphics"), so mixed-{G,A}
                              stepped through all 12 frames without a screen of any
  m83-pb-protect-{G,A}        a 65:24 frame: PROTECT > FRAME > OK, then ERASE > FRAME > OK, which a protected frame refuses
  m83-pb-malformed-{G,A}      five files: an L 65:24 JPEG truncated at half, one whose Exif pixel size says 4000x1500,
                              one whose SOF0 says 4000x1500, an empty file and an intact L 65:24; a screen per frame"""
import argparse
import os
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV  # noqa: E402  (installs the write guard)

sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, RUNS, size  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from m80_tools.playback_runs import FINE_RAW  # noqa: E402
from m82_tools.stock_raw import OPEN, REFLECT, SETTINGS, STOCK_SIZES  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
FILES = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m83/malformed')
# run with m59-experimental/m83/run-one.sh, which reads the scene from here (qual80 takes only m83-* names under the guard)
SCENES = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m83/scenes')
SCENE = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual78/scene-m78-c2-resize-32.bmp')
PLAN = 'm83-prov/plan-m83-pb'
RATIOS = ('6524', '43', '54', '176', '235', '76')
OK, D, R, BACK = 'P:menu_ok_button', 'P:selector.down::4', 'P:selector.right::4', 'P:disp_back_button'
PLAY = ['R:100', 'P:playback_button', 'R:150']
STEP = [R, 'R:80', 'SAVE']
# A JPEG-only frame opens the playback menu on ERASE (no RAF: RAW CONVERSION unavailable), so PROTECT is three rows down
PROTECT = PLAY + [OK, 'R:80', D, 'R:20', D, 'R:20', D, 'R:20', 'SAVE', OK, 'R:80', 'SAVE', OK, 'R:80', 'SAVE', OK, 'R:80',
                  'SAVE', BACK, 'R:60', BACK, 'R:60', BACK, 'R:60', 'SAVE', 'P:delete_button', 'R:80', 'SAVE', OK, 'R:80',
                  'SAVE', OK, 'R:200', 'SAVE']
SHOTS = {'s169': 'S16:9', 's11': 'S1:1'}


def card_args(paths):
    return [a for i, p in enumerate(paths, 1) for a in ('--card-file', f'DCIM/100_FUJI/DSCF{i:04d}.JPG={Path(p).as_posix()}')]


def write(name, stage, args, steps, names, scene=SCENE):
    (Q / f'{name}-stage.txt').write_text(stage + '\n')
    if stage == 'G':
        (Q / f'{name}-plan.txt').write_text(PLAN + '\n')
    (Q / f'{name}-args.txt').write_text(' '.join(['--sensor-scene', SCENE.as_posix(), *args]) + '\n')
    (Q / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
    (Q / f'{name}-build.txt').write_text('4\n')
    (Q / f'{name}-apo.txt').write_text('OFF\n')
    (Q / f'{name}-limit.txt').write_text('3600 900\n')
    (SCENES / f'scene-{name}.bmp').write_bytes(scene.read_bytes())
    names.append(name)


def exif_size(data, width, height):
    """Rewrite the Exif PixelX/YDimension values (tags 0xa002/0xa003) in place; refuses when either is absent."""
    tiff = data.index(b'Exif\0\0') + 6
    little = data[tiff:tiff + 2] == b'II'
    end = '<' if little else '>'
    done = 0
    for tag, value in ((0xa002, width), (0xa003, height)):
        for kind in (4, 3):
            pattern = struct.pack(end + 'HHI', tag, kind, 1)
            at = data.find(pattern, tiff)
            if at > 0:
                data[at + 8:at + 12] = struct.pack(end + 'I', value) if kind == 4 else struct.pack(end + 'HH', value, 0)
                done += 1
                break
    if done != 2:
        raise SystemExit('Exif pixel size not found')


def sof_size(data, width, height):
    """The main image's SOF0, found by walking the top-level markers (the Exif thumbnail inside APP1 has its own)."""
    at = 2
    while data[at] == 0xff and data[at + 1] != 0xc0:
        at += 2 + struct.unpack_from('>H', data, at + 2)[0]
    if data[at:at + 2] != b'\xff\xc0':
        raise SystemExit('SOF0 not found')
    data[at + 5:at + 9] = struct.pack('>HH', height, width)


def malformed():
    FILES.mkdir(parents=True, exist_ok=True)
    good = (RUNS / 'm80-pb-info-l6524' / 'DSCF0001.JPG').read_bytes()
    out = {'truncated': good[:len(good) // 2], 'empty': b''}
    for kind, edit in (('exif-4000x1500', exif_size), ('sof-4000x1500', sof_size)):
        data = bytearray(good)
        edit(data, 4000, 1500)
        out[kind] = bytes(data)
    paths = []
    for kind in ('truncated', 'exif-4000x1500', 'sof-4000x1500', 'empty'):
        p = FILES / f'{kind}.jpg'
        p.write_bytes(out[kind])
        paths.append(p)
    return paths + [RUNS / 'm80-pb-info-l6524' / 'DSCF0001.JPG']


def write_jobs():
    names = []
    raw_scene = Q / 'scene-m81-gconv-A-l169.bmp'
    for shot in SHOTS:
        src = RUNS / f'm83-sr-{shot}'
        files = ['--card-file', f'DCIM/100_FUJI/DSCF0001.JPG={(src / "DSCF0001.JPG").as_posix()}',
                 '--card-file', f'DCIM/100_FUJI/DSCF0001.RAF={(src / "DSCF0001.RAF").as_posix()}']
        for kind, develop in (('q', SETTINGS), ('r', REFLECT)):
            write(f'm83-src-{kind}-{shot}', 'A', files, ['R:100'] + OPEN + develop + ['SAVE'], names, raw_scene)
    mixed = ([RUNS / f'm80-pb-info-l{r}' / 'DSCF0001.JPG' for r in ('32', '169')] +
             [RUNS / f'm82-sr-{n}' / 'DSCF0001.JPG' for n in ('m169', 'm11', 's32')] +
             [RUNS / f'm80-pb-info-l{r}' / 'DSCF0001.JPG' for r in RATIOS] +
             [RUNS / f'm80-pb-info-{s}6524' / 'DSCF0001.JPG' for s in 'ms'])
    bad = malformed()
    for stage in 'GA':
        write(f'm83-pb-mixed-{stage}', stage, card_args(mixed), PLAY + [BACK, 'R:60', 'SAVE'] + STEP * (len(mixed) - 1), names)
        write(f'm83-pb-protect-{stage}', stage, card_args([RUNS / 'm80-pb-info-l6524' / 'DSCF0001.JPG']), PROTECT, names)
        write(f'm83-pb-malformed-{stage}', stage, card_args(bad), PLAY + ['SAVE'] + STEP * (len(bad) - 1), names)
    (Q / 'm83-pb.txt').write_text('\n'.join(names) + '\n')
    print(len(names), 'jobs in', Q / 'm83-pb.txt')


def write_mixed2():
    names = []
    mixed = ([RUNS / f'm80-pb-info-l{r}' / 'DSCF0001.JPG' for r in ('32', '169')] +
             [RUNS / f'm82-sr-{n}' / 'DSCF0001.JPG' for n in ('m169', 'm11', 's32')] +
             [RUNS / f'm80-pb-info-l{r}' / 'DSCF0001.JPG' for r in RATIOS] +
             [RUNS / f'm80-pb-info-{s}6524' / 'DSCF0001.JPG' for s in 'ms'])
    for stage in 'GA':
        write(f'm83-pb-mixed2-{stage}', stage, card_args(mixed), PLAY + ['SAVE'] + STEP * (len(mixed) - 1), names)
    (Q / 'm83-pb2.txt').write_text('\n'.join(names) + '\n')
    print(len(names), 'jobs in', Q / 'm83-pb2.txt')


def shots(workers):
    def one(name):
        out = f'm83-sr-{name}'
        arguments = (*media(), '--chart', '--control', '--drive',
                     text(quality(FINE_RAW) + size(STOCK_SIZES.index(SHOTS[name]))))
        command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
                   '--output', str(RUNS / out), '--native', *map(str, arguments)]
        env = {k: v for k, v in os.environ.items() if k not in ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY',
                                                               'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB')}
        with open(RUNS / f'{out}.log', 'w') as log:
            code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
        (RUNS / f'{out}.exit').write_text(f'{code}\n')
        return out, code
    with ThreadPoolExecutor(workers) as pool:
        for name, code in pool.map(one, SHOTS):
            print(name, code, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    if args.stage == 'shots':
        return shots(args.workers)
    if args.stage == 'write':
        return write_jobs()
    if args.stage == 'write2':
        return write_mixed2()
    raise SystemExit('unknown stage ' + args.stage)


if __name__ == '__main__':
    main()
