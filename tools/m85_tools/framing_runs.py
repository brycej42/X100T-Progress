# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 NATIVE FRAMING runs (X100T_M85_FRAMING.md, B-15): the approved still_effects runner through scan_run.py (each
SHOW also records the scanout metadata, and with EVF=1 the finder's panel and main plane), with the calibrated scene
framing_chart.py as the sensor scene (CHART=1, --film-scene 1), over the proposed default (Thumb-2 for the four
management files, playback hooks on). FRAMING=1 links mod/x100t_framing.c (the composer hook at 0x13117a0); the
"-stock" jobs are the same drive without it (the M84 defect, and stock's own aspects as the control).

  lcd[-stock]      one DISP press to live view; L 3:2, 16:9, 1:1 and each added L ratio shown and shot; back to
                   L 3:2 (clearing); L 65:24 through a half press, the Q menu, four DISP presses, playback
                   and back (exposure compensation, AE-L and manual focus are ADC-ladder controls the approved
                   emulator lacks, B-19: they run on the experimental runtime);
                   M 65:24 and S 65:24 shown and shot; L 16:9 (clearing to a stock aspect).
  evf-R[-stock]    L ratio R (picker position: 32 16:9 11 6524 17:6=176 235 43 54 76), live view, then the finder
                   lever (EVF_OVF) once and twice, each shown with both displays captured, and a shot in the finder.
  recall-a         L 65:24 chosen, shown, then a stock power-off that saves the camera memory (--save-media).
  recall-b         boots from recall-a's memory: live view shown, then a shot (custom-setting / power-cycle recall).

    python reports/m85_tools/framing_runs.py JOB [JOB ...]     (outputs reports/custom-run/m85-fr-JOB)"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import PROV  # noqa: E402  (installs the write guard)
from m85_tools.probe import launch  # noqa: E402

FOUR = 'x100t_fx_recipes.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_profiles.c'
FLAGS = ['--native', '--after', '14', '--cache', '2', '--seed', '305441741', '--strength', 'off', '--size', 'small',
         '--shots', '0', '--film-scene', '1', '--card-budget', '400000']
MEDIA = ['--media', 'reports/custom-run/build7']
# x100t_framing_report in the framing build (306,988 B image), the display instances' clip shadows, and the
# composer's published clip shadow 0x178d79c (x, y, w, h halfwords)
PEEK = [['0x5eaf1c', '0x10'], ['0xc613b0', '0x10'], ['0xc61554', '0x10'], ['0x178d79c', '0x8']]
SIZE = 'OPEN FILMROW UP UP UP EXE_M {} EXE_M EXIT WAIT2'
POSITIONS = {'32': 0, '169': 1, '11': 2, '6524': 3, '43': 4, '54': 5, '176': 6, '235': 7, '76': 8}
SHOT = 'SHOW BURST0.3 WAIT2'


def size(moves):
    return SIZE.format(' '.join(moves))


def lcd():
    d = ['WAIT1', 'SHOW', 'DISP_B', 'WAIT1', SHOT]
    d += [size(['DOWN']), SHOT] * 8                                           # L 16:9, 1:1, 65:24 ... 7:6
    d += [size(['UP'] * 8), 'SHOW']                                           # L 3:2: clearing
    d += [size(['DOWN'] * 3), 'SHOW', 'HALF', 'SHOW', 'K_Q', 'WAIT1', 'SHOW', 'K_Q', 'WAIT1', 'SHOW']
    d += ['DISP_B', 'WAIT1', 'SHOW'] * 4
    d += ['PLAYBACK', 'WAIT1', 'SHOW', 'K_PLAY', 'WAIT2', 'SHOW']
    d += [size(['DOWN'] * 9), SHOT, size(['DOWN'] * 9), SHOT]                 # M 65:24, S 65:24
    d += [size(['UP'] * 20), 'SHOW']                                          # L 16:9
    return ' '.join(d)


def evf(ratio):
    d = ['WAIT1', 'DISP_B', 'WAIT1', size(['DOWN'] * POSITIONS[ratio]), 'SHOW']
    d += ['EVF_OVF', 'WAIT2', 'SHOW', 'EVF_OVF', 'WAIT2', 'SHOW', 'EVF_OVF', 'WAIT2', 'SHOW', SHOT]
    return ' '.join(d)


def job(name):
    stock = name.endswith('-stock')
    base = name[:-6] if stock else name
    env = dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', X100T_FRAMING='0' if stock else '1', SCAN='1', CHART='1')
    flags = FLAGS + MEDIA
    if base == 'lcd':
        drive = lcd()
    elif base.startswith('evf-'):
        env['EVF'] = '1'
        drive = evf(base.split('-')[1])
    elif base == 'recall-a':
        drive = ' '.join(['WAIT1', 'DISP_B', 'WAIT1', size(['DOWN'] * 3), 'SHOW'])
        flags = flags + ['--save-media']
    elif base == 'recall-b':
        drive = ' '.join(['WAIT2', 'SHOW', 'DISP_B', 'WAIT1', SHOT])
        flags = FLAGS + ['--media', 'reports/custom-run/m85-fr-recall-a' + ('-stock' if stock else '')]
    else:
        raise SystemExit(f'unknown job {name}')
    peek = PROV / 'framing' / 'peek.json'
    peek.parent.mkdir(parents=True, exist_ok=True)
    if not peek.exists():
        peek.write_bytes(json.dumps(PEEK).encode() + b'\n')
    return name, launch('m85-fr-' + name, flags + ['--peek', str(peek), '--drive', drive], env)


def main():
    with ThreadPoolExecutor(len(sys.argv[1:])) as pool:
        for name, code in pool.map(job, sys.argv[1:]):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
