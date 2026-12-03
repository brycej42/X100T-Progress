# SPDX-License-Identifier: GPL-2.0-or-later
"""M48 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native,
with M47's key helpers (reports/m47_tools/runs.py) and the FILM EFFECTS pages.
Stages:
  clarity  the M47 clarity chart runs again with the optimized clarity: 0, +2, +5, -3, -5 and every effect together;
           RAW+JPEG (FINE+RAW) at L 3:2 and S 1:1 with +3; the camera-side film scene (scale 0.67) OFF and +5
  reset    FILM EFFECTS RESET (reports/m48_tools/reset_keys.py): CANCEL; OK after saving C3, with the card saved;
           stock SHOOTING MENU RESET with every effect set
  reset-b  restart from m48-reset-ok's saved media: the page after restart; and C3 selected after restart
The clarity runs are compared with their M47 counterparts by reports/m48_tools/compare.py, the reset runs by
reports/m48_tools/reset_check.py.
Emulator only; no camera.
Usage: python reports/m48_tools/runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import CHART, OFF, QUALITY, keys, run  # noqa: E402
from x100t_dev.custom_run import OUT, effects, save, select, text  # noqa: E402
from m48_tools.reset_keys import VALUES, back, cancel, confirm, pages, stock_reset  # noqa: E402

CLARITY = (('0', 0), ('plus2', 2), ('plus5', 5), ('minus3', 8), ('minus5', 10))   # stored: 1-5 +, 6-10 -
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67)


def clarity(stored):
    return (0, 0, 0, 0, 0, 0, 0, stored)


def jobs(stage):
    if stage == 'clarity':
        out = [(f'm48-clarity-{name}', (*CHART, '--drive', keys(clarity(stored)))) for name, stored in CLARITY]
        out.append(('m48-all-effects', (*CHART, '--drive', keys((2, 1, 4, 0, 2, 2, 2, 3)))))
        out += [(f'm48-raw-{label}-clarity', (*CHART, '--big-card', '--drive', keys(clarity(3), k, before=QUALITY)))
                for k, label in ((0, 'L-3x2'), (8, 'S-1x1'))]
        out += [('m48-scene-off', (*SCENE, '--drive', keys(OFF))), ('m48-scene-clarity-plus5', (*SCENE, '--drive', keys(clarity(5))))]
        return out
    peek = ('--peek', DEV / 'reports/m48_tools/peek-reset.json')
    if stage == 'reset':
        return [('m48-reset-cancel', (*CHART, *peek, '--drive', text(effects(VALUES) + cancel() + pages()))),
                ('m48-reset-back', (*CHART, *peek, '--drive', text(effects(VALUES) + back() + pages()))),
                ('m48-reset-ok', (*CHART, *peek, '--save-media', '--halt', '--drive',
                                  text(effects(VALUES) + save(3) + confirm() + pages()))),
                ('m48-reset-stock', (*CHART, *peek, '--drive', text(effects(VALUES) + stock_reset() + pages())))]
    if stage == 'reset-b':
        media = ('--media', OUT / 'm48-reset-ok', '--chart', *peek)
        return [('m48-reset-restart', (*media, '--drive', text(pages()))),
                ('m48-reset-restart-c3', (*media, '--drive', text(select(3) + pages())))]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('clarity', 'reset', 'reset-b'))
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
