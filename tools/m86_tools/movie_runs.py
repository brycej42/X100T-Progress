# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 13 (X100T_M86_MOVIE.md): real movie recording on the X100T, started and stopped with Fn1 (stock's default
MOVIE button), a still before and after it. The M85 "movie" runs and m86-mv-b11-A/-G chose DRIVE row 8, which is MOTION
PANORAMA on this camera (their s11-s13.png): their stop at 0xfff6f000 belongs to panorama, not to movie.

m86-mvd-* (one second of recording, encoder trace) and m86-mvf-* (a still, a movie stopped early, a still; the proposed
default) were written by hand beside them; their inputs are in m60/qual80.

    python reports/m86_tools/movie_runs.py write      jobs m86-mov-*, list m86/mov.txt"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402,F401  (installs the write guard)
from m86_tools.conv_runs import PICTURE, Q, SCENES, X  # noqa: E402

D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
SCENE = '--sensor-scene ' + (Q.parent / 'qual74/scene-m74-f-a-fbkt.bmp').as_posix()
MOVIE = ['P:fn1_button', 'R:300', 'R:300', 'R:300', 'P:fn1_button', 'R:600']
FILM = lambda downs: [OK, 'R:50', *[D] * 5, OK, 'R:50', *[D] * downs, 'R:30', OK, 'R:50', BACK, 'R:100']


def jobs():
    tail = ['SHOT', 'R:300', 'SAVE']
    plan = 'm84-prov/plan-m84-thumb-pb1'
    return {'stock-b11': ('A', '11', None, ['R:100', 'SHOT', 'R:300', *MOVIE, *tail]),
            'stock-b10': ('A', '10', None, ['R:100', *MOVIE, *tail]),
            'mod-b11': ('G', '11', plan, ['R:100', 'SHOT', 'R:300', *MOVIE, *tail]),
            'mod-film-b11': ('G', '11', plan, ['R:100', *FILM(11), 'SHOT', 'R:300', *MOVIE, *tail])}


def write():
    names = []
    for short, (stage, build, plan, steps) in jobs().items():
        name = 'm86-mov-' + short
        if (Q / f'{name}-steps.txt').exists():
            continue
        files = dict(stage=stage, apo='OFF', build=build, limit='3600 900', steps=' '.join(steps), args=SCENE)
        if plan:
            files['plan'] = plan
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        shutil.copyfile(PICTURE, SCENES / f'scene-{name}.bmp')
        names.append(name)
    (X / 'm86/mov.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(names)


if __name__ == '__main__':
    write()
