# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 NATIVE FRAMING runs (X100T_M84_FRAMING.md, B-15): the approved still_effects runner through scan_run.py (each SHOW
also records the scanout's main-plane clip), in the opt-in framing build over the proposed default (Thumb-2 for the
four management files, playback hooks on, X100T_FRAMING=1). The emulator's own sensor scene feeds both live view and
the stills (no host chart), so a saved JPEG can be compared with the live view it was framed in.

  lcd        one DISP press (from the information screen to live view); L 3:2, L 16:9 and L 1:1 (stock clips), then
             each added L ratio, every one shown and shot (BURST); back to
             L 3:2 (clearing); L 65:24 with a half press, the Q menu and four DISP presses; M 65:24 and S 65:24, shown and
             shot; L 16:9 (clearing to a stock aspect). Peeks the framing report and the display clip shadows.
  evf-R-N    L ratio R chosen, then N presses of the finder lever (EVF_OVF) with the geometry routine's calls
             recorded (CALLS:1143320: mode, output, p3, p4 and the caller per call); the peek after the run holds the
             last narrowed clip. Read only: nothing feeds back into emulation. (The VIEW MODE button, EVF_LCD, has no
             checked body input in this emulator: the first attempt refused it, m59-experimental/m84/attempts/
             framing-view-mode-key.)

    python reports/m84_tools/framing_runs.py JOB [JOB ...]     (outputs reports/custom-run/m84-fr-JOB)"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m84_tools.probe import launch  # noqa: E402

FOUR = 'x100t_fx_recipes.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_profiles.c'
ENV = dict(X100T_THUMB=FOUR, X100T_PLAYBACK='1', X100T_FRAMING='1', SCAN='1')
FLAGS = ['--native', '--media', 'reports/custom-run/build7', '--after', '14', '--cache', '2', '--seed', '305441741',
         '--strength', 'off', '--size', 'small', '--shots', '0']
# x100t_framing_report in this build (306,732 B image), and the two display instances' clip shadows (0xc613b4/0xc613b8
# + instance * 0x1a4: origin x << 16 | y, size (w - 1) << 16 | (h - 1), as 0x964cac flushes them)
PEEK = [['0x5eae1c', '0x10'], ['0xc613b0', '0x10'], ['0xc61554', '0x10']]
SIZE = 'OPEN FILMROW UP UP UP EXE_M {} EXE_M EXIT WAIT2'
RATIOS = {'6524': 3, '43': 4, '54': 5, '176': 6, '235': 7, '76': 8}     # picker positions with the mod (L 3:2 is 0)


def size(moves):
    return SIZE.format(' '.join(moves))


def lcd():
    shot = 'SHOW BURST0.3 WAIT2'
    # The card's settings open on the information screen, which shows no live view (the first attempt,
    # m59-experimental/m84/attempts/framing-lcd-detail-screen): one DISP press first.
    d = ['WAIT1', 'SHOW', 'DISP_B', 'WAIT1', shot]
    d += [size(['DOWN']), 'SHOW'] * 2                                         # L 16:9, L 1:1
    d += [size(['DOWN']), shot] * 6                                           # L 65:24 ... L 7:6
    d += [size(['UP'] * 8), 'SHOW']                                           # L 3:2
    d += [size(['DOWN'] * 3), 'SHOW', 'HALF', 'SHOW', 'K_Q', 'WAIT1', 'SHOW', 'K_Q', 'WAIT1', 'SHOW']
    d += ['DISP_B', 'WAIT1', 'SHOW'] * 4
    d += [size(['DOWN'] * 9), shot, size(['DOWN'] * 9), shot]                 # M 65:24, S 65:24
    d += [size(['UP'] * 20), 'SHOW']                                          # L 16:9
    return ' '.join(d)


def evf(ratio, presses):
    # live view first (the card opens on the information screen, where the geometry routine is not called at all:
    # m59-experimental/m84/attempts/framing-evf-info-screen, framing report 0 calls)
    d = ['WAIT1', 'DISP_B', 'WAIT1', size(['DOWN'] * RATIOS[ratio]), 'SHOW']
    for _ in range(presses):
        d += ['CALLS:1143320', 'EVF_OVF', 'WAIT2', 'SHOW', 'STATE', 'CALLS_STOP']
    return ' '.join(d)


def job(name):
    if name == 'lcd':
        drive = lcd()
    elif name.startswith('evf-'):
        _, ratio, presses = name.split('-')
        drive = evf(ratio, int(presses))
    elif name == 'watch':
        # the geometry routine is never called in these runs (framing report 0 calls, CALLS:1143320 empty, LCD and
        # finder): find which code writes the main-plane clip shadow (0xc61554) when L 16:9 is chosen from L 3:2
        drive = ' '.join(['WAIT1', 'DISP_B', 'WAIT1', 'SHOW', 'WATCH:c61540:c61580', size(['DOWN']), 'SHOW',
                          'WATCH_STOP'])
    elif name == 'calls':
        # the clip shadow's writer is FUN_00964294 (0x9642f0/0x9642fc, m84-fr-watch), reached through FUN_0096af54 and
        # FUN_0096c9e4: record which caller hands them the clip when L 16:9 and then L 65:24 are chosen
        drive = ' '.join(['WAIT1', 'DISP_B', 'WAIT1', 'SHOW', 'CALLS:96af54,96c9e4', size(['DOWN']), 'SHOW',
                          size(['DOWN', 'DOWN']), 'SHOW', 'CALLS_STOP'])
    elif name == 'watch2':
        # FUN_00964294 is fed each frame by FUN_01204fd8 from the shadow rectangle at 0x178d79c (dirty bit 4 of
        # 0x178d75c; m84-fr-calls): find what writes that shadow when L 16:9 is chosen
        drive = ' '.join(['WAIT1', 'DISP_B', 'WAIT1', 'SHOW', 'WATCH:178d798:<private rev>', size(['DOWN']), 'SHOW',
                          'WATCH_STOP'])
    elif name == 'calls2':
        # the shadow is rewritten each frame by FUN_012054e4 from a layer descriptor (r0) handed in by FUN_013113b0
        # (m84-fr-watch2): record the descriptor pointer and caller before and after L 16:9 is chosen
        drive = ' '.join(['WAIT1', 'DISP_B', 'WAIT1', 'SHOW', 'CALLS:12054e4,13113b0', 'WAIT1', 'CALLS_STOP',
                          size(['DOWN']), 'SHOW', 'CALLS:12054e4,13113b0', 'WAIT1', 'CALLS_STOP'])
    else:
        raise SystemExit(f'unknown job {name}')
    peek = PROV / 'framing' / 'peek.json'
    peek.parent.mkdir(parents=True, exist_ok=True)
    if not peek.exists():
        peek.write_bytes(json.dumps(PEEK).encode() + b'\n')
    return name, launch('m84-fr-' + name, FLAGS + ['--peek', str(peek), '--drive', drive], ENV)


def main():
    with ThreadPoolExecutor(len(sys.argv[1:])) as pool:
        for name, code in pool.map(job, sys.argv[1:]):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
