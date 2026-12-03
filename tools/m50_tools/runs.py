# SPDX-License-Identifier: GPL-2.0-or-later
"""M50 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native.
Emulator only; no camera.

Stages:
  films   card film correctness on the camera-side scene (--film-scene 0.67; the bounded chart is written after film
          processing and cannot show films): each base-only card film (200 classic-chrome, 201 pro-neg-hi, 203 eterna,
          204 classic-neg) against its base chosen in stock's picker, and PROVIA
  save    SAVE CURRENT SETTINGS: Eterna + every effect set by hand, saved, card kept (m50-save-every); the same on a
          card holding REC00001.JSN (no replacement, REC00002 created); a recipe-applied hidden film (Velvia) and a
          card film saved; CANCEL; no card and a full card (a write-protected card keeps stock's menu from opening:
          run m50-save-locked of the first pass, so it is not a save case); the 40-recipe card (library full)
  save-b  cold boots from the saved cards: m50-save-every's recipe applied after resetting everything (JPEG, and
          RAW+JPEG), and the collision card listed
  fav     FAVORITE RECIPES on the M49 library card (C2 B_CC.JSN, C5 H_ALL.JSN): assign the applied recipe to an empty
          slot, replace an occupied one, remove (the slot's own recipe applied), CANCEL, OK with no recipe applied,
          all seven slots; each then recalled through stock's SELECT CUSTOM SETTING; cards kept
  fav-b   cold boots from the assign and all-seven cards: the list, then C1 and C7 recalled
  cuts    a power cut at several points of a recipe save (store state 3), card kept
  cuts-b  a cold boot from each cut card
Usage: python reports/m50_tools/runs.py STAGE [--workers N]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import keys, run  # noqa: E402
from m47_tools.runs import QUALITY  # noqa: E402
from x100t_dev.custom_run import OK, BACK, OUT, effects, select, tab, text  # noqa: E402

CARDS = DEV / 'reports/m50-prov/cards'
OFF = (0,) * 8
# (name, film value): stock base, then the card film built on it (value 24 + ID - 200).
FILMS = (('provia', 0), ('cc', 13), ('card200', 24), ('pnh', 12), ('card201', 25), ('eterna', 14), ('card203', 27),
         ('cneg', 15), ('card204', 28))


def films_card():
    """Card films 200-202 of the M30 page card, plus 203 (base eterna) and 204 (base classic-neg), nothing hidden."""
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'films.json'
    if not path.exists():
        src = json.loads((DEV / 'reports/m30-prov/page/hidden.json').read_text())
        spec = {f'FUJIMOD/FILMS/{n}': src[f'FUJIMOD/FILMS/{n}'] for n in ('200.JSN', '201.JSN', '202.JSN')}
        spec['FUJIMOD/FILMS/203.JSN'] = json.dumps(dict(name='Base eterna', base='eterna'), indent=1) + '\n'
        spec['FUJIMOD/FILMS/204.JSN'] = json.dumps(dict(name='Base classic-neg', base='classic-neg'), indent=1) + '\n'
        spec['FUJIMOD/SETTINGS.JSN'] = '{}\n'
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + '\n')
    return path


EVERY = ((2, 1, 4, 2, 2, 2, 2, 7), 14)          # (effect values, film): Eterna + every effect
PEEK = ('--peek', DEV / 'reports/m50_tools/peek-actions.json')
M49_CARDS = DEV / 'reports/m49-prov/cards'
CUTS = (0, 300_000, 1_000_000, 3_000_000, 10_000_000)


def save(row=36, confirm=True):
    """SAVE CURRENT SETTINGS (row 36 while the card has no recipe, else 37), OK on OK or CANCEL, out of the menu."""
    keys_ = tab(5, row) + [OK, OK, 'SHOW'] + (['UP', OK] if confirm else [OK]) + ['SHOW', BACK, 'EXIT', 'WAIT2']
    return keys_


def favorite(slot, confirm=True):
    """FAVORITE RECIPES (row 38 on a card with recipes), slot C1-C7, OK on OK or CANCEL, out of the menu."""
    return tab(5, 38) + [OK, f'ROW{slot - 1}', 'SHOW', OK, 'SHOW'] + (['UP', OK] if confirm else [OK]) + [BACK, 'EXIT', 'WAIT2']


def favorites_list():
    return tab(5, 38) + [OK, 'SHOW', BACK, 'EXIT']


def apply(row):
    return tab(5, 36) + [OK, f'ROW{row}', OK, 'EXIT']


def collision_card():
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'collision.json'
    if not path.exists():
        spec = json.loads(films_card().read_text())
        spec['FUJIMOD/RECIPES/REC00001.JSN'] = json.dumps(dict(v=1, name='Kept', film_simulation='Astia'), indent=1) + '\n'
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + '\n')
    return path


def jobs(stage):
    films = ('--media', OUT / 'build7', '--chart', '--recipe-card', films_card(), *PEEK)
    values, film = EVERY
    manual = keys(values, film=film).split()
    if stage == 'save':
        return [('m50-save-every', (*films, '--save-media', '--halt', '--drive', text(manual + save()))),
                ('m50-save-collision', ('--media', OUT / 'build7', '--chart', '--recipe-card', collision_card(), *PEEK, '--save-media', '--halt',
                                        '--drive', text(manual + save(37)))),
                ('m50-save-velvia', ('--media', OUT / 'build7', '--chart', '--recipe-card', M49_CARDS / 'library.json', *PEEK,
                                     '--drive', text(apply(4) + save(37) + apply(0) + apply(9)))),
                ('m50-save-card', (*films, '--drive', text(keys((0,) * 8, film=24).split() + save() + effects((1, 1, 0, 0, 0, 0, 0, 0)) + ['FILM0'] + apply(0)))),
                ('m50-save-cancel', (*films, '--drive', text(manual + save(confirm=False)))),
                ('m50-save-nocard', (*films, '--no-card', '--shots', 0, '--drive', text(save()))),
                ('m50-save-fullcard', ('--media', OUT / 'build7', '--full-card', *PEEK, '--shots', 0, '--drive', text(save()))),
                ('m50-save-full', ('--media', OUT / 'build7', '--chart', '--recipe-card', M49_CARDS / 'many.json', *PEEK, '--drive', text(save(37))))]
    if stage == 'save-b':
        reset = effects((0,) * 8) + ['FILM0']
        return [('m50-save-every-b', ('--media', OUT / 'm50-save-every', '--chart', *PEEK, '--drive', text(reset + apply(0)))),
                ('m50-save-every-raw', ('--media', OUT / 'm50-save-every', '--chart', *PEEK, '--drive', text(QUALITY + reset + apply(0)))),
                ('m50-save-collision-b', ('--media', OUT / 'm50-save-collision', '--chart', *PEEK, '--drive', text(apply(1))))]
    library = ('--media', OUT / 'build7', '--chart', '--recipe-card', M49_CARDS / 'library.json', *PEEK)
    if stage == 'fav':
        kept = ('--save-media', '--halt')
        everything = apply(0)
        for slot in range(1, 8):
            everything += favorite(slot)
        return [('m50-fav-assign', (*library, *kept, '--drive', text(apply(0) + favorite(1) + favorites_list() + select(1)))),
                ('m50-fav-replace', (*library, *kept, '--drive', text(apply(2) + favorite(2) + favorites_list() + select(2)))),
                ('m50-fav-remove', (*library, *kept, '--drive', text(apply(1) + favorite(2) + favorites_list() + select(2)))),
                ('m50-fav-cancel', (*library, *kept, '--drive', text(apply(0) + favorite(3, confirm=False) + favorites_list()))),
                ('m50-fav-norecipe', (*library, '--drive', text(favorite(1) + favorites_list()))),
                ('m50-fav-all', (*library, *kept, '--drive', text(everything + favorites_list() + select(7))))]
    if stage == 'fav-b':
        return [('m50-fav-assign-b', ('--media', OUT / 'm50-fav-assign', '--chart', *PEEK, '--drive', text(favorites_list() + select(1)))),
                ('m50-fav-all-b', ('--media', OUT / 'm50-fav-all', '--chart', *PEEK, '--drive', text(favorites_list() + select(7))))]
    if stage == 'cuts':
        return [(f'm50-cut{c}', (*films, '--shots', 0, '--save-media', '--drive', text(manual + tab(5, 36) + [OK, OK, 'UP', f'RCUT{c}'])))
                for c in CUTS]
    if stage == 'cuts-b':
        return [(f'm50-cut{c}-b', ('--media', OUT / f'm50-cut{c}', '--chart', *PEEK, '--drive', text(tab(5, 36) + ['SHOW', 'EXIT'])))
                for c in CUTS]
    if stage == 'films':
        scene = ('--media', OUT / 'build7', '--film-scene', 0.67, '--recipe-card', films_card())
        return [(f'm50-scene-{name}', (*scene, '--drive', keys(OFF, film=film))) for name, film in FILMS]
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
