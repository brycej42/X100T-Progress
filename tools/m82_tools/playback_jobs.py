# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track A (X100T_M82_PLAYBACK_ACTIVATION.md): stage-G playback jobs with M81's hook plan (m81-prov/plan-m81; the M82
default image is byte-identical to the one it was made from) over M80's sources for all six added ratios at L, M and S
(reports/custom-run/m80-pb-info-*), plus stock (stage A) counterparts.

    python reports/m82_tools/playback_jobs.py      # writes m60/qual80 jobs and m82-pb.txt

Jobs:
  m82-pb-crop-{G,A}-<size>  CROP, M81's centered three-step zoom, from each of the 18 sources (stage A only for L)
  m82-pb-crop1-G-l<r>       CROP at one zoom step, box moved right twice, from each L source
  m82-pb-erase-{G,A}-l6524  ERASE FRAME on an added-size file
  m82-pb-mixed-{G,A}        a card with stock 3:2 and 16:9 files and one file of every added ratio at L, stepped
                            through in playback with the info screen"""
import shutil
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
QUAL = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
SCENE = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual78/scene-m78-c2-resize-32.bmp')
PLAN = 'm81-prov/plan-m81'
RATIOS = ('6524', '43', '54', '176', '235', '76')
OK, D, R, BACK = 'P:menu_ok_button', 'P:selector.down::4', 'P:selector.right::4', 'P:disp_back_button'
PLAY = ['R:100', 'P:playback_button', 'R:150']
# A JPEG-only frame opens the playback menu on ERASE (RAW CONVERSION is unavailable without a RAF), so CROP is one row
# down. M81's crop jobs had a RAF and went down twice; the first M82 batch did that here and reached RESIZE
# (kept in m59-experimental/m82/pb-misrouted-1).
CROP_MENU = [OK, 'R:80', D, 'R:20', OK, 'R:80']
CROP3 = PLAY + CROP_MENU + ['ROT:command_dial:1', 'R:40'] * 3 + [OK, 'R:80', OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE']
CROP1 = PLAY + CROP_MENU + ['ROT:command_dial:1', 'R:40', R, 'R:30', R, 'R:30', OK, 'R:80', OK, 'R:200', 'UNTILJPG:2:3000', 'SAVE']
ERASE = PLAY + ['P:delete_button', 'R:80', OK, 'R:80', OK, 'R:200', 'SAVE']
MIXED = PLAY + ['P:disp_back_button', 'R:60'] + [R, 'R:80'] * 8 + ['SAVE']


def card(*sources):
    out = []
    for index, source in enumerate(sources, 1):
        out += ['--card-file', f'DCIM/100_FUJI/DSCF{index:04d}.JPG={(RUNS / source / "DSCF0001.JPG").as_posix()}']
    return out


def write(name, stage, args, steps, jobs):
    (QUAL / f'{name}-stage.txt').write_text(stage + '\n')
    if stage == 'G':
        (QUAL / f'{name}-plan.txt').write_text(PLAN + '\n')
    (QUAL / f'{name}-args.txt').write_text(' '.join(['--sensor-scene', SCENE.as_posix(), *args]) + '\n')
    (QUAL / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
    (QUAL / f'{name}-build.txt').write_text('4\n')
    (QUAL / f'{name}-apo.txt').write_text('OFF\n')
    (QUAL / f'{name}-limit.txt').write_text('3600 900\n')
    shutil.copyfile(SCENE, QUAL / f'scene-{name}.bmp')
    jobs.append(name)


def main():
    jobs = []
    for size in 'lms':
        for ratio in RATIOS:
            source = f'm80-pb-info-{size}{ratio}'
            write(f'm82-pb-crop-G-{size}{ratio}', 'G', card(source), CROP3, jobs)
            if size == 'l':
                write(f'm82-pb-crop-A-{size}{ratio}', 'A', card(source), CROP3, jobs)
                write(f'm82-pb-crop1-G-{size}{ratio}', 'G', card(source), CROP1, jobs)
    for stage in 'GA':
        write(f'm82-pb-erase-{stage}-l6524', stage, card('m80-pb-info-l6524'), ERASE, jobs)
        write(f'm82-pb-mixed-{stage}', stage, card('m80-pb-info-l32', 'm80-pb-info-l169', *[f'm80-pb-info-l{r}' for r in RATIOS]), MIXED, jobs)
    (QUAL / 'm82-pb.txt').write_text('\n'.join(jobs) + '\n')
    print(len(jobs), 'jobs in', QUAL / 'm82-pb.txt')


if __name__ == '__main__':
    main()
