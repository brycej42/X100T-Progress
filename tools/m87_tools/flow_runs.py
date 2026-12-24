# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 sections 6, 7 and 17 (X100T_M87_FAVORITE_PROTECTION.md, X100T_M87_CUSTOM_PROFILE_NAMES.md, X100T_M87_RECIPES.md): the menu workflows
on the proposed default image, native keys, with stock power-offs and cold boots between them.

  guard    C4 takes Rolloff; ASSIGN over it answered CANCEL, menu closed at the question, then OK; power-off
  guardb   the same card and NAND: the favorites after a cold boot, C4 recalled
  backup   a card whose SETTINGS.JSN was cut mid-write and whose SETTINGS.BAK is whole: favorites, then a new assignment
  names    C3 STR, C1 a 15-character name, C5 the same name as C3; the three lists; power-off
  namesb   the same card and NAND: the lists, C3 emptied (DELETE one, DELETE all, SET with no text), the lists
  slots    all seven slots: favorites A on C1 C3 C5 C7, B on C2 C4 C6; each recalled and shown; power-off      slotsb  after a cold boot
  saves    slots' card and NAND: stock's EDIT/SAVE CUSTOM SETTING over each of the seven favorites, another film each: CANCEL on C4, then OK on all seven;
           power-off      savesb  after a cold boot, each recalled and shown
  library  Rolloff duplicated and CLASSIC CHROME's settings saved as a new recipe, NIGHT; power-off
  libraryb after a cold boot: NIGHT made C2's favorite and then renamed NIGHTS, Vignette Provia updated with VIGNETTE STRONG, both compared with
           the present settings; power-off      libraryc  after a cold boot, the lists, C2 recalled, the updated recipe applied
  rollnames  names' card on the image with every option: FILM ROLL's FILM RECIPE list, a name typed for C6, the list again
  ext      the value widths of the new rows (fx_value_extents.json)

    python reports/m87_tools/flow_runs.py run JOB ... [--workers N]     python reports/m87_tools/flow_runs.py sheets"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m87_tools.bracket_runs import CARD, FLAGS, FRESH, RUNS  # noqa: E402
from m87_tools.probe import launch  # noqa: E402
from m53_tools.runs import manage  # noqa: E402
from m64_tools.update_jobs import update  # noqa: E402
from m67_tools.recipe_runs import compare  # noqa: E402
from x100t_dev.custom_run import CREATIVE_ROW, DUPLICATE_ROW, OK, tab, text, vignette  # noqa: E402

HALT = ['--save-media', '--halt']
OUT = ' DISP_B EXIT WAIT1'
RECIPE = lambda n: f'OPEN LEFT ROW5 RIGHT ROW36 EXE_M ROW{n} EXE_M EXIT WAIT1'         # 0 Vignette Provia, 1 Rolloff
FAVORITE = lambda slot: f'OPEN LEFT ROW5 RIGHT ROW38 EXE_M ROW{slot - 1} EXE_M'          # its question
YES = 'UP EXE_M WAIT2'
FAVORITES = 'OPEN LEFT ROW5 RIGHT ROW38 EXE_M SHOW'
SELECT, SAVE = 'OPEN LEFT ROW2 RIGHT ROW15 EXE_M', 'OPEN LEFT ROW2 RIGHT ROW16 EXE_M'
RECALL = lambda slot: f'{SELECT} ROW{slot - 1} EXE_M EXIT WAIT2'
# the film on the standard screen, then the effects' values: the RECIPES cursor follows RECIPES only, not a C1-C7 recall (M67)
SHOWN = 'WAIT1 SHOW OPEN LEFT ROW5 RIGHT ROW35 EXE_M SHOW DISP_B EXIT WAIT1'
NAMES_ROW = 'ROW47'         # CUSTOM SETTING NAMES in the default image; 49 when FILM ROLL and FRAMING STYLE are built in
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. '


def name(slot, value):
    """CUSTOM SETTING NAMES: the slot, each character from the list, SET and its question."""
    keys = f'OPEN LEFT ROW5 RIGHT {NAMES_ROW} EXE_M ROW0 EXE_M ROW{slot - 1} EXE_M WAIT1 '
    # the driver moves at most 24 rows at a time, and the character list has 39
    keys += ' '.join(f'ROW2 EXE_M {"ROW19 " if LETTERS.index(c) > 22 or before > 22 else ""}ROW{LETTERS.index(c)} EXE_M'
                     for c, before in zip(value, [0, *map(LETTERS.index, value)]))
    return f'{keys} SHOW ROW4 EXE_M SHOW EXE_M WAIT2 SHOW{OUT}'


RECIPES, ROLL_LIST = 'OPEN LEFT ROW5 RIGHT ROW36 EXE_M', 'OPEN LEFT ROW5 RIGHT ROW47 EXE_M ROW2 EXE_M'
LISTS = f'{SAVE} SHOW{OUT} {SELECT} SHOW{OUT} OPEN LEFT ROW5 RIGHT ROW46 EXE_M ROW1 EXE_M SHOW DISP_B{OUT}'
BRACKET = lambda row, slot: f'ROW{row} EXE_M ROW{slot - 1} EXE_M WAIT1'


SEVEN_FILMS = (1, 3, 13, 20, 14, 15, 12)       # one film for each slot: ASTIA, Velvia, CLASSIC CHROME, ACROS, two added films, PRO Neg. Hi
OVER = lambda slot: f'{SAVE} ROW{slot - 1} EXE_M EXE_M DISP_B SHOW'       # SAVE CURRENT SETTINGS, BACK: the question
RECIPE_NAME = 'OPEN LEFT ROW5 RIGHT ROW45 EXE_M'       # NAME RECIPE: RECIPE 0 (NEW RECIPE first), NAME 1, CHARACTER 2, DELETE 3, SET 4


def typed(value, before=0):
    """Characters from the page's list, which opens on the last one chosen (as in name())."""
    at = [LETTERS.index(c) for c in value]
    return ' '.join(f'ROW2 EXE_M {"ROW19 " if i > 22 or b > 22 else ""}ROW{i} EXE_M' for i, b in zip(at, [before, *at]))


def cut_card():
    """The guard's card after a cut: SETTINGS.JSN stops in the middle, SETTINGS.BAK holds the text before the change."""
    files = json.loads((DEV / CARD).read_text())
    whole = '{\n "recipes": {\n  "c4": "B_ROLL.JSN"\n }\n}\n'
    files['FUJIMOD/SETTINGS.JSN'], files['FUJIMOD/SETTINGS.BAK'] = whole[:20], whole
    (PROV / 'flow').mkdir(exist_ok=True)
    path = PROV / 'flow/cut-card.json'
    path.write_bytes((json.dumps(files, indent=1) + '\n').encode())
    return str(path)


def jobs():
    media = lambda n: ['--media', f'reports/custom-run/m87-flow-{n}']
    return {
        'guard': (FRESH + HALT, f'{RECIPE(1)} {FAVORITE(4)} SHOW {YES}{OUT} {RECIPE(0)} {FAVORITE(4)} SHOW EXE_M WAIT1{OUT} {FAVORITES}{OUT} '
                                f'{FAVORITE(4)} DISP_B DISP_B EXIT WAIT1 {FAVORITES}{OUT} {FAVORITE(4)} {YES}{OUT} {FAVORITES}{OUT}'),
        'guardb': (media('guard'), f'{FAVORITES}{OUT} {RECIPE(1)} {RECALL(4)} {SHOWN}'),
        'backup': (FRESH[:2] + ['--recipe-card', cut_card()], f'{FAVORITES}{OUT} {RECALL(4)} {SHOWN} {RECIPE(0)} {FAVORITE(2)} SHOW {YES}{OUT} {FAVORITES}{OUT}'),
        'names': (FRESH + HALT, f'{name(3, "STR")} {name(1, "KODACHROME II-9")} {name(5, "STR")} {LISTS}'),
        'namesb': (media('names'), f'{LISTS} OPEN LEFT ROW5 RIGHT {NAMES_ROW} EXE_M ROW0 EXE_M ROW2 EXE_M WAIT1 SHOW ROW3 EXE_M ROW0 EXE_M SHOW ROW3 EXE_M ROW1 EXE_M SHOW '
                                   f'ROW4 EXE_M SHOW EXE_M WAIT2{OUT} {LISTS}'),
        'slots': (FRESH + HALT, ' '.join(f'{RECIPE((n + 1) % 2)} {FAVORITE(n)} {YES}{OUT}' for n in range(1, 8)) + f' {FAVORITES}{OUT} ' +
                  ' '.join(f'{RECALL(n)} {SHOWN}' for n in range(1, 8))),
        'slotsb': (media('slots'), f'{FAVORITES}{OUT} ' + ' '.join(f'{RECALL(n)} {SHOWN}' for n in range(1, 8))),
        'saves': (media('slots') + HALT, f'{FAVORITES}{OUT} FILM{SEVEN_FILMS[3]} {OVER(4)} EXE_M SHOW EXIT WAIT1 {FAVORITES}{OUT} '
                                         + ' '.join(f'FILM{f} {OVER(n)} UP EXE_M EXIT WAIT2' for n, f in enumerate(SEVEN_FILMS, 1)) + f' {FAVORITES}{OUT}'),
        'savesb': (media('saves'), f'{FAVORITES}{OUT} FILM0 ' + ' '.join(f'{RECALL(n)} {SHOWN}' for n in range(1, 8)) + f' {SAVE} ROW6 EXE_M SHOW DISP_B EXIT'),
        'library': (FRESH + HALT, f'{text(manage(DUPLICATE_ROW, 1))} FILM13 {RECIPE_NAME} ROW0 EXE_M ROW0 EXE_M WAIT1 {typed("NIGHT")} SHOW ROW4 EXE_M SHOW EXE_M WAIT3 SHOW '
                                  f'ROW0 EXE_M SHOW{OUT} {RECIPES} SHOW{OUT}'),
        'libraryb': (media('library') + HALT, f'FILM0 {RECIPE(3)} {FAVORITE(2)} SHOW {YES}{OUT} {FAVORITES}{OUT} '
                     f'{RECIPE_NAME} ROW0 EXE_M ROW4 EXE_M WAIT1 {typed("S")} SHOW ROW4 EXE_M SHOW EXE_M WAIT3 SHOW{OUT} {FAVORITES}{OUT} '
                     f'{text(vignette(3, CREATIVE_ROW))} WAIT1 {text(update(0))} {text(compare(0))} {text(compare(3))} {RECIPES} SHOW{OUT}'),
        'libraryc': (media('libraryb'), f'{RECIPES} SHOW{OUT} {FAVORITES}{OUT} {RECALL(2)} {SHOWN} {RECIPE(0)} {SHOWN}'),
        'rollnames': (media('names'), f'{ROLL_LIST} SHOW DISP_B DISP_B EXIT WAIT1 {name(6, "NIGHT").replace(NAMES_ROW, "ROW49")} {ROLL_LIST} SHOW DISP_B DISP_B EXIT'),
        'ext': (FRESH, text(tab(5, 46) + [OK]) + f' {BRACKET(1, 4)} {BRACKET(2, 4)} {BRACKET(3, 4)} SHOW {BRACKET(1, 7)} SHOW{OUT} '
                + text(tab(5, 47) + [OK]) + f' {BRACKET(1, 2)} SHOW {BRACKET(1, 3)} SHOW{OUT} ' +
                f'{text(tab(5, 48))} EXE_M ROW1 EXE_M WAIT1 SHOW EXE_M ROW2 EXE_M WAIT1 SHOW EXE_M ROW3 EXE_M WAIT1 SHOW EXIT'),
    }


def run(n):
    flags, keys = jobs()[n]
    extra = {'X100T_FILM_ROLL': '1', 'X100T_FRAMING_STYLE': '1'} if n in ('ext', 'rollnames') else {}
    if n in ('savesb', 'libraryc', 'rollnames'):
        flags = flags + ['--peek', str(PROV / 'stack/peek-stacks.json')]
    return n, launch('m87-flow-' + n, FLAGS + flags + ['--shots', '0', '--after', '5', '--drive', f'WAIT1 {keys}'], extra)


def sheets():
    from PIL import Image
    for n in jobs():
        d = RUNS / f'm87-flow-{n}'
        if not (d / 'run.json').exists():
            continue
        r = json.loads((d / 'run.json').read_text())
        shown = sorted(d.glob('drive-*-panel.png'))
        print(n, r.get('failure'), r.get('code_bytes'), len(shown), 'screens')
        if shown:
            sheet = Image.new('RGB', (480 * 4, 320 * ((len(shown) + 3) // 4)))
            for i, p in enumerate(shown):
                sheet.paste(Image.open(p).convert('RGB').resize((480, 320)), (i % 4 * 480, i // 4 * 320))
            sheet.save(PROV / f'flow/{n}.png')


if __name__ == '__main__':
    if sys.argv[1] == 'sheets':
        sheets()
    else:
        names, workers = sys.argv[2:], 1
        if '--workers' in names:
            i = names.index('--workers')
            workers, names = int(names[i + 1]), names[:i]
        with ThreadPoolExecutor(workers) as pool:
            for n, code in pool.map(run, names):
                print(n, code, flush=True)
