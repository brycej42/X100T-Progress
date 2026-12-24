# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 section 6 (X100T_M84_CUSTOM_SETTINGS_BKT.md): stock bracketing traced end to end, passively. Experimental-runner
jobs in m60/qual80 (run with m59-experimental/m84/queue.sh), M74's bracket setup (manual focus, 1/500 s, f/8, the
declared empty face results that continuous-class captures wait for; X100T_BRACKET_REPORT.md).

Acquisitions are counted from the bus's own observation of the image input's RAW channel registers (BW/BWE: the window
0xfff10000 (peripheral_19_image_input, catalog x100t body.json), RAW channel 2 enable +0x35c and channel 3 +0x378,
input.rs prepare_raw_channel), never from program state. Developments are counted from the files (one JPEG per
development) and, with the mod installed, from the still pass's own report (x100t_fx_reports, PEEK before and after).
M74 named the image input "exr2-isp-input" and got no values; its model name is exr2-isp-image-input.

    python reports/m84_tools/bkt_trace.py write     # m84-bkt-*, listed in m60/qual80/m84-bkt.txt

Jobs (DRIVE rows from X100T_M74_MULTIFRAME_CAPTURE.md):
  m84-bkt-a-single   stock, STILL IMAGE, one press
  m84-bkt-a-fsim     stock, FILM SIMULATION BKT (row 4)
  m84-bkt-a-ae       stock, AE BKT (row 2)
  m84-bkt-a-iso      stock, ISO BKT (row 3)
  m84-bkt-a-wb       stock, WHITE BALANCE BKT (row 5)
  m84-bkt-a-dr       stock, DYNAMIC RANGE BKT (row 6)
  m84-bkt-g-single   plan B (ARM, playback hooks), STILL IMAGE
  m84-bkt-g-fsim     plan B, FILM SIMULATION BKT"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m84_tools import DEV  # noqa: E402  (installs the write guard)

Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
SCENES = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m84/scenes')
SCENE = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual74/scene-m74-f-a-fbkt.bmp')
PLAN_B = 'm84-prov/plan-m84-arm-pb1'
REPORTS = 0x5f0600            # x100t_fx_reports in plan-m84-arm-pb1 (plan.json symbols)
INPUT = 0xfff10000            # peripheral_19_image_input
D, OK = 'P:selector.down::4', 'P:menu_ok_button'
SETUP = ['R:100', 'S:focus_mode_selector:M', 'S:shutter_speed_dial:500', 'S:aperture_ring:8']
ROWS = dict(single=0, ae=2, iso=3, fsim=4, wb=5, dr=6)
FRAMES = dict(single=1, ae=3, iso=3, fsim=3, wb=3, dr=3)


def steps(mode, mod):
    drive = ['P:drive_button', 'R:50'] + [D] * ROWS[mode] + [OK, 'R:100']
    peek = [f'PEEK:{REPORTS:#x}:128'] if mod else []
    return (SETUP + drive + peek + ['DEV:exr2-isp-image-input', f'BW:{INPUT + 0x340:#x}:{INPUT + 0x380:#x}', 'SHOT',
            f'UNTILJPG:{FRAMES[mode]}:3000', 'BWE', 'DEV:exr2-isp-image-input'] + peek + ['SAVE'])


def write():
    names = []
    jobs = [(f'm84-bkt-a-{m}', 'A', m) for m in ROWS] + [(f'm84-bkt-g-{m}', 'G', m) for m in ('single', 'fsim')]
    SCENES.mkdir(parents=True, exist_ok=True)
    for name, stage, mode in jobs:
        if (Q / name).exists():
            print('kept', name, '(already run)')
            continue
        (Q / f'{name}-stage.txt').write_bytes(f'{stage}\n'.encode())
        if stage == 'G':
            (Q / f'{name}-plan.txt').write_bytes(f'{PLAN_B}\n'.encode())
        (Q / f'{name}-args.txt').write_bytes(f'--sensor-scene {SCENE.as_posix()} --face-results empty\n'.encode())
        (Q / f'{name}-steps.txt').write_bytes((' '.join(steps(mode, stage == 'G')) + '\n').encode())
        (Q / f'{name}-build.txt').write_bytes(b'4\n')
        (Q / f'{name}-apo.txt').write_bytes(b'OFF\n')
        (Q / f'{name}-limit.txt').write_bytes(b'3600 900\n')
        (SCENES / f'scene-{name}.bmp').write_bytes(SCENE.read_bytes())
        names.append(name)
    (Q / 'm84-bkt.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs in', Q / 'm84-bkt.txt')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('write',))
    parser.parse_args()
    write()


if __name__ == '__main__':
    main()
