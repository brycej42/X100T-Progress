# SPDX-License-Identifier: GPL-2.0-or-later
"""M53 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native.
Emulator only; no camera.

Stages:
  persist    the restart discrepancy (X100T_M53_PERSISTENCE.md). Each saves media one way, then -b boots from it and shoots
             without choosing a film. build7 itself was saved after a stock power-off with ASTIA (FILM1) chosen.
             m53-r-{film}-{how}: film eterna (14) or velvia (3); how: live (no shot, no --halt), shot (JPEG, no --halt),
             raw (RAW+JPEG, no --halt), halt (a shot, then --halt: stock power-off)
  persist-b  the cold boots
  fixed, fixed-b  after the harness fix: JPEG and RAW+JPEG shots saved with --save-media alone, then cold boots
  setup      stock SET-UP and the shooting pages, every page shown, to find stock text entry
  manage     DUPLICATE RECIPE and DELETE RECIPE on the M49 library card (C2 B_CC.JSN, C5 H_ALL.JSN): duplicate B_CC and
             apply the copy; delete A_PROV; delete B_CC (a favorite: refused); CANCEL on each; duplicate on the 40-recipe
             card (library full); cards kept
  manage-c   the copy applied from the saved duplicate card
  manage-b   cold boots from the duplicate and delete cards: the list, and the copy applied
Usage: python reports/m53_tools/runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import QUALITY, keys, run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from x100t_dev.custom_run import BACK, DELETE_ROW, DUPLICATE_ROW, OK, OUT, effects, select, tab, text  # noqa: E402

SCALE = 0.67
OFF = (0,) * 8
SCENE = ('--media', OUT / 'build7', '--film-scene', SCALE)
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'
MANY = DEV / 'reports/m49-prov/cards/many.json'
PEEK = ('--peek', DEV / 'reports/m53_tools/peek-manage.json')
# Library positions on the M49 card (M49 POSITIONS): A_PROV 0, B_CC 1, ..., H_ALL 8 (Eterna, every effect).


def manage(row, position, confirm=True):
    """DUPLICATE RECIPE or DELETE RECIPE: the recipe at position, OK on OK or CANCEL, out of the menu."""
    return tab(5, row) + [OK, f'ROW{position}', 'SHOW', OK, 'SHOW'] + (['UP', OK] if confirm else [OK]) + ['SHOW', BACK, 'EXIT', 'WAIT2']
FILMS = (('eterna', 14), ('velvia', 3))
HOW = {'live': ('--shots', 0), 'shot': (), 'raw': (), 'halt': ('--halt',)}


def persist():
    out = []
    for slug, value in FILMS:
        for how, extra in HOW.items():
            drive = keys(OFF, film=value).split()
            if how == 'raw':
                drive = QUALITY + drive
            out.append((f'm53-r-{slug}-{how}', (*SCENE, *extra, '--save-media', '--drive', text(drive))))
    return out


def jobs(stage):
    if stage == 'persist':
        return persist()
    if stage == 'fixed':
        # After the harness fix: the same paths with --save-media alone (no --halt), which now powers off first.
        out = []
        for slug, value in FILMS:
            out.append((f'm53-f-{slug}-shot', (*SCENE, '--save-media', '--drive', keys(OFF, film=value))))
            out.append((f'm53-f-{slug}-raw', (*SCENE, '--save-media', '--drive', text(QUALITY + keys(OFF, film=value).split()))))
        return out
    if stage == 'fixed-b':
        return [(name + '-b', ('--media', OUT / name, '--film-scene', SCALE, '--drive', 'WAIT2')) for name, _ in jobs('fixed')]
    if stage == 'persist-b':
        return [(name + '-b', ('--media', OUT / name, '--film-scene', SCALE, '--drive', 'WAIT2')) for name, _ in persist()]
    library = ('--media', OUT / 'build7', '--chart', '--recipe-card', LIBRARY, *PEEK)
    kept = ('--save-media', '--halt')
    if stage == 'manage':
        listing = recipes()
        return [('m53-m-dup', (*library, *kept, '--drive', text(manage(DUPLICATE_ROW, 1) + listing + recipes(2)))),
                ('m53-m-del', (*library, *kept, '--drive', text(manage(DELETE_ROW, 0) + listing))),
                ('m53-m-del-fav', (*library, *kept, '--drive', text(manage(DELETE_ROW, 1) + listing))),
                ('m53-m-dup-cancel', (*library, *kept, '--drive', text(manage(DUPLICATE_ROW, 1, False) + listing))),
                ('m53-m-del-cancel', (*library, *kept, '--drive', text(manage(DELETE_ROW, 0, False) + listing))),
                ('m53-m-dup-full', ('--media', OUT / 'build7', '--chart', '--recipe-card', MANY, *PEEK, '--drive', text(manage(DUPLICATE_ROW, 0)))),
                ('m53-m-apply-cc', (*library, '--drive', text(recipes(1))))]
    if stage == 'manage-c':
        # The copy (REC00001.JSN, position 9 after H_ALL) applied from the saved card, against B_CC applied (m53-m-apply-cc).
        return [('m53-m-dup-apply', ('--media', OUT / 'm53-m-dup', '--chart', *PEEK, '--drive', text(recipes(9))))]
    if stage == 'manage-b':
        return [('m53-m-dup-b', ('--media', OUT / 'm53-m-dup', '--chart', *PEEK, '--drive', text(recipes()))),
                ('m53-m-del-b', ('--media', OUT / 'm53-m-del', '--chart', *PEEK, '--drive', text(recipes())))]
    if stage == 'setup':
        # The right column's rows are numbered across tabs; DOWN past SHOOTING 6 walks into SET-UP.
        pages = ['OPEN', 'LEFT', 'ROW5', 'RIGHT', 'ROW35'] + ['DOWN'] * 40 + ['DOWN', 'SHOW'] * 30 + ['EXIT']
        return [('m53-u-setup', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(pages)))]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
