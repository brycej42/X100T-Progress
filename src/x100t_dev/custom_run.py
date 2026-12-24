# SPDX-License-Identifier: GPL-2.0-or-later
"""C1-C7 effect settings, driven by native keys. Every run is a real emulated boot.

Key scripts use still_effects tokens: ROW<n> moves stock's cursor to a row, FILM<v> chooses a film in the
picker, EXIT leaves the menu. `damaged` edits one settings file on a copy of a card, and nothing else.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

ENGLISH = Path('reports/film-ui/lang/english3')
OUT = Path('reports/custom-run')
OK, BACK = 'EXE_M', 'DISP_B'
# Stock's cursor is a global row index, seven rows to a tab.
ROWS_PER_TAB = 7
# M46: the effects are on SHOOTING 6 (column row 5), row 35, the FILM EFFECTS page: GRAIN EFFECT, HALATION EFFECT,
# COLOR CHROME EFFECT, COLOR CHROME FX BLUE. Lists show values in display order; COLOR shows WARM, NEUTRAL, RED.
EFFECTS_TAB, FILM_EFFECTS_ROW = 5, 35
RECIPES_ROW = 36                # M49: the RECIPES row after FILM EFFECTS, while the card has a recipe
SAVE_ROW = 37                   # M50: SAVE CURRENT SETTINGS after RECIPES (row 36 while the card has no recipe)
DUPLICATE_ROW, DELETE_ROW = 39, 40   # M53: after FAVORITE RECIPES (38), listed while the card has a recipe
UPDATE_ROW = 41                      # M64: UPDATE RECIPE after DELETE RECIPE, listed with them
GRAIN_PAGE, HALATION_PAGE, CHROME_ROW, BLUE_ROW = 0, 1, 2, 3
COLOR_ROWS = {0: 0, 2: 1, 1: 2}     # stored halation color -> list row
CLARITY_ROW = 4
LEAKS_PAGE, PAGE_RESET_ROW = 5, 6     # M55: LIGHT LEAKS before FILM EFFECTS RESET
# M56: CREATIVE EFFECTS is SHOOTING MENU 6's last row: 41 with a recipe library (after DELETE RECIPE), 38 without.
# M64: 42 with a library (after UPDATE RECIPE).
CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY = 42, 38


def borders(on, style, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > FILM BORDERS: BORDERS and STYLE by native keys, then out of the menu."""
    return tab(EFFECTS_TAB, row) + [OK, 'ROW0', OK] + choose(0, on) + choose(1, style) + [BACK, BACK, 'EXIT']


NEGATIVE_ROW = 1    # M58: CREATIVE EFFECTS > NEGATIVE, after FILM BORDERS
STAMP_PAGE = 2      # M57: CREATIVE EFFECTS > DATE STAMP; M58: after NEGATIVE


def negative(on, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > NEGATIVE by native keys, then out of the menu."""
    return tab(EFFECTS_TAB, row) + [OK] + choose(NEGATIVE_ROW, on) + [BACK, 'EXIT']


def stamp(on, style=0, format=0, corner=0, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > DATE STAMP: STAMP, STYLE, FORMAT and CORNER by native keys, then out of the menu."""
    return (tab(EFFECTS_TAB, row) + [OK, f'ROW{STAMP_PAGE}', OK] + choose(0, on) + choose(1, style) + choose(2, format) +
            choose(3, corner) + [BACK, BACK, 'EXIT'])
MONO_PAGE = 3       # M64: CREATIVE EFFECTS > MONOCHROMATIC COLOR, after DATE STAMP


def mono_row(step):
    """The list row of a MONOCHROMATIC COLOR step: -9 is row 0, as the manual lists them."""
    return step + 9


def mono_color(wc, mg, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > MONOCHROMATIC COLOR: WARM-COOL and MAGENTA-GREEN (-9..+9) by native keys, then out of the menu."""
    return (tab(EFFECTS_TAB, row) + [OK, f'ROW{MONO_PAGE}', OK] + choose(0, mono_row(wc)) + choose(1, mono_row(mg)) +
            [BACK, BACK, 'EXIT'])


VIGNETTE_ROW = 5    # M79: CREATIVE EFFECTS > VIGNETTE, after SETTING CONTROL (OFF, WEAK, MEDIUM, STRONG)


def vignette(grade, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > VIGNETTE by native keys, then out of the menu."""
    return tab(EFFECTS_TAB, row) + [OK] + choose(VIGNETTE_ROW, grade) + [BACK, 'EXIT']


SKIN_ROW = 6        # M82: CREATIVE EFFECTS > SMOOTH SKIN EFFECT, after VIGNETTE (OFF, WEAK, STRONG)


def smooth_skin(level, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > SMOOTH SKIN EFFECT by native keys, then out of the menu."""
    return tab(EFFECTS_TAB, row) + [OK] + choose(SKIN_ROW, level) + [BACK, 'EXIT']


CLARITY_ROWS = {5: 0, 4: 1, 3: 2, 2: 3, 1: 4, 0: 5, 6: 6, 7: 7, 8: 8, 9: 9, 10: 10}   # stored clarity -> list row (+5 first)
CUSTOM_TAB, SELECT_ROW, EDIT_ROW = 2, 15, 16
# Slot: film value and six effect values. C2 is RED on ACROS; C5 is all effects Off.
SLOTS = {1: (3, (2, 1, 0, 0, 0, 0)), 2: (20, (0, 0, 3, 1, 0, 0)), 3: (15, (0, 0, 0, 0, 2, 2)), 4: (14, (1, 0, 2, 0, 1, 0)),
         5: (11, (0, 0, 0, 0, 0, 0)), 6: (13, (0, 0, 1, 2, 0, 0)), 7: (1, (1, 0, 0, 0, 0, 1))}
SECTOR = 512
# Stock's own controls for the first recipe: color +2, sharpness -1, highlight +1, shadow -2, NR -1.
# Each popup's rows are in stock's list order, which differs by setting: readback confirms the result.
DIRECT_TONES = (['OPEN', 'LEFT', 'ROW1', 'RIGHT', 'ROW8', OK, 'ROW0', OK, 'ROW9', OK, 'ROW3', OK, 'ROW10', OK, 'ROW1', OK, 'ROW11', OK, 'ROW4', OK, 'ROW12', OK, 'ROW3', OK, 'EXIT'])


def tab(tab_row, row):
    return ['OPEN', 'LEFT', f'ROW{tab_row}', 'RIGHT', f'ROW{row}']


def choose(row, value_row):
    """On a page: open the row's list and take one entry."""
    return [f'ROW{row}', OK, f'ROW{value_row}', OK]


def effects(values):
    """Every effect by native keys through the FILM EFFECTS pages. Values in stored order: grain roughness, grain size,
    halation strength, halation color, Color Chrome, FX Blue, then halation size and clarity (M47; 0 when omitted)."""
    size = values[6] if len(values) > 6 else 0
    clarity = values[7] if len(values) > 7 else 0
    keys = tab(EFFECTS_TAB, FILM_EFFECTS_ROW) + [OK]
    keys += [f'ROW{GRAIN_PAGE}', OK] + choose(0, values[0]) + choose(1, values[1]) + [BACK]
    keys += [f'ROW{HALATION_PAGE}', OK] + choose(0, values[2]) + choose(1, COLOR_ROWS[values[3]]) + choose(2, size) + [BACK]
    keys += choose(CHROME_ROW, values[4]) + choose(BLUE_ROW, values[5]) + choose(CLARITY_ROW, CLARITY_ROWS[clarity])
    if len(values) > 8:         # M55: LEAKS, COLOR, EXPIRED; callers with eight values drive exactly what they did
        keys += [f'ROW{LEAKS_PAGE}', OK] + choose(0, values[8]) + choose(1, values[9]) + choose(2, values[10]) + [BACK]
    keys += [BACK, 'EXIT']   # leave on the SHOOTING list, so stock reopens there
    return keys


def save(slot):
    """EDIT/SAVE, SAVE CURRENT SETTINGS, then OK in stock's confirmation. Slot is 1-7."""
    return tab(CUSTOM_TAB, EDIT_ROW) + [OK, f'ROW{slot - 1}', OK, OK, BACK, 'UP', OK, 'EXIT']


def select(slot):
    return tab(CUSTOM_TAB, SELECT_ROW) + [OK, f'ROW{slot - 1}', OK, 'EXIT']


def text(keys):
    return ' '.join(keys)


def build_slot(slot):
    film, values = SLOTS[slot]
    return [f'FILM{film}'] + effects(values) + save(slot)


def records(medium, geometry, magic=b'FXST'):
    """Sectors holding settings records of one format (M57 FXST in FXSETS.BIN/.ALT; FXS2 for the M45-M56 EFFECTS
    files), by generation, and every settings file's directory entry."""
    found, entries = {}, {}
    for sector in range(geometry['data_start'], geometry['data_start'] + 65536):
        block = bytes(medium.sector(sector))
        if block[:4] == magic:
            found[struct.unpack_from('<I', block, 8)[0]] = sector
        for name in (b'FXSETS  BIN', b'FXSETS  ALT', b'EFFECTS BIN', b'EFFECTS ALT'):
            at = block.find(name)
            if at >= 0:
                entries[name] = sector, at
    return found, entries


def damaged(source, target, kind):
    """A copy of a card with its newest settings record damaged one way."""
    from fujimod._native.emulator import CardMedium
    target.mkdir(parents=True, exist_ok=True)
    for name in ('nand.bin', 'packet.txt'):
        (target / name).write_bytes((source / name).read_bytes())
    medium = CardMedium.restored((source / 'card.bin').read_bytes())
    found, _ = records(medium, json.loads(medium.geometry()))
    newest = max(found)
    if kind == 'both':
        chosen = list(found.values())
    else:
        chosen = [found[newest]]
    for sector in chosen:
        block = bytearray(medium.sector(sector))
        block[100] ^= 0xff
        medium.write_sectors(sector, bytes(block))
    (target / 'card.bin').write_bytes(medium.to_bytes())
    return sorted(found)


def full(source, target):
    """A copy of a card with every free cluster marked used. Its files, including the settings pair, stay."""
    from fujimod._native.emulator import CardMedium
    target.mkdir(parents=True, exist_ok=True)
    for name in ('nand.bin', 'packet.txt'):
        (target / name).write_bytes((source / name).read_bytes())
    medium = CardMedium.restored((source / 'card.bin').read_bytes())
    geometry = json.loads(medium.geometry())
    start, sectors, clusters = geometry['fat_start'], geometry['fat_sectors'], geometry['clusters']
    fat = bytearray(b''.join(bytes(medium.sector(start + index)) for index in range(sectors)))
    for cluster in range(2, clusters + 2):
        if not struct.unpack_from('<I', fat, cluster * 4)[0] & 0x0fffffff:
            struct.pack_into('<I', fat, cluster * 4, 0x0fffffff)
    for copy in range(2):
        medium.write_sectors(start + copy * sectors, bytes(fat))
    info = bytearray(medium.sector(geometry['partition_start'] + 1))
    struct.pack_into('<II', info, 488, 0, 2)
    medium.write_sectors(geometry['partition_start'] + 1, bytes(info))
    (target / 'card.bin').write_bytes(medium.to_bytes())


def run(name, *arguments):
    output = OUT / name
    if (output / 'run.json').exists():
        return name, 0
    log = open(OUT / f'{name}.log', 'w')
    # M40: through the canonical launcher, which verifies the emulator, records the launch and keeps the exit status.
    command = [sys.executable, '-m', 'x100t_dev.launch', '--', '-m', 'x100t_dev.still_effects', '--output', str(output), '--native',
               *map(str, arguments)]
    return name, subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=os.environ).returncode


def batch(jobs, workers):
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(lambda job: run(job[0], *job[1]), jobs))
    for name, code in results:
        print(name, code, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('build', 'slots', 'behavior', 'cards', 'cuts', 'final', 'icons', 'recipes', 'cardfilms', 'last', 'tone'))
    parser.add_argument('--workers', type=int, default=7)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    built = OUT / 'build7'
    media = ('--media', built)
    english = ('--media', ENGLISH)
    if args.stage == 'build':
        # One slot per session: long English sessions with shots crash the host, and each hand-over is a cold boot.
        source = ENGLISH
        for slot in SLOTS:
            batch([(f'build{slot}', ('--media', source, '--shots', 0, '--save-media', '--halt', '--drive', text(build_slot(slot))))], 1)
            source = OUT / f'build{slot}'
    elif args.stage == 'slots':
        jobs = []
        for slot, (film, values) in SLOTS.items():
            jobs.append((f'slot{slot}', (*media, '--lamps', '--drive', text(select(slot)))))
            jobs.append((f'ref{slot}', (*english, '--lamps', '--film', film, '--drive', text(effects(values)))))
        batch(jobs, args.workers)
    elif args.stage == 'last':
        from .nested_menu_run import drive
        jobs = [(f'last{slot}', (*media, '--lamps', '--drive', text(select(slot)))) for slot in SLOTS]
        jobs.append(('last-nested', (*english, '--lamps', '--drive', drive((2, 0, 3, 1, 2, 2)))))
        batch(jobs, args.workers)
    elif args.stage == 'tone':
        n = 'reports/native-recipes/'
        tone = ('--media', built, '--recipe-card', n + 'tone.json', '--lamps')
        plain = ('--media', built, '--recipe-card', n + 'plain.json', '--lamps')
        singles = ('--media', built, '--recipe-card', n + 'singles.json', '--lamps')
        mixed = ('--media', built, '--recipe-card', n + 'mixed.json', '--lamps')
        direct = select(1) + DIRECT_TONES
        jobs = [('tone-recipe', (*tone, '--save-media', '--halt', '--drive', text(select(1)))),
                ('tone-direct-a', (*plain, '--shots', 0, '--save-media', '--halt', '--drive', text(direct))),
                ('tone-cancel', (*tone, '--drive', text(tab(CUSTOM_TAB, SELECT_ROW) + [OK, 'ROW0', BACK, 'EXIT']))),
                ('tone-none', tone),
                ('tone-rejected', (*tone, '--drive', text(select(2)))),
                ('tone-rejected-ref', (*plain, '--drive', text(select(2)))),
                ('tone-quick', (*tone, '--dial', '--drive', f'K_Q DIAL-1 SHOW {OK}')),
                ('tone-mono', (*mixed, '--drive', text(select(1)))),
                ('tone-mixed', (*mixed, '--drive', text(select(2))))]
        jobs += [(f'tone-key{slot}', (*singles, '--drive', text(select(slot)))) for slot in range(1, 8)]
        batch(jobs, args.workers)
        batch([('tone-boot', ('--media', OUT / 'tone-recipe', '--lamps')),
               ('tone-direct', ('--media', OUT / 'tone-direct-a', '--lamps'))], args.workers)
    elif args.stage == 'cardfilms':
        from .film_surfaces import script
        cards = ('--media', ENGLISH, '--recipe-card', 'reports/recipes/films.json')
        slots = ('--media', built, '--recipe-card', 'reports/recipes/recipe-films.json', '--lamps')
        batch([
            ('cf-200', (*cards, '--lamps', '--drive', 'FILM24')),
            ('cf-201', (*cards, '--lamps', '--drive', 'FILM25')),
            ('cf-203', (*cards, '--lamps', '--drive', 'FILM27')),
            ('cf-ref15', (*english, '--lamps', '--film', 15)),
            ('cf-eterna', (*english, '--lamps', '--film', 14)),
            ('cf-bad', ('--media', ENGLISH, '--recipe-card', 'reports/recipes/bad-films.json', '--lamps', '--drive', 'FILM24')),
            ('cf-save', (*cards, '--shots', 0, '--save-media', '--halt', '--drive', text(['FILM25'] + save(3)))),
            ('cf-recipe', (*slots, '--drive', text(select(1)))),
            ('cf-recipe-ref-a', (*cards, '--shots', 0, '--save-media', '--halt', '--drive', text(['FILM25'] + effects((1, 0, 3, 1, 0, 0))))),
            ('cf-recipe-bad', (*slots, '--drive', text(select(2)))),
            ('cf-surf24', (*cards, '--shots', 0, '--drive', script(24))),
            ('cf-surf25', (*cards, '--shots', 0, '--drive', script(25))),
            ('cf-surf27', (*cards, '--shots', 0, '--drive', script(27))),
        ], args.workers)
        batch([
            ('cf-boot', ('--media', OUT / 'cf-save', '--lamps', '--drive', text(select(3)))),
            ('cf-gone', ('--media', OUT / 'cf-save', '--card-from', ENGLISH, '--lamps', '--drive', text(select(3)))),
            ('cf-recipe-ref', ('--media', OUT / 'cf-recipe-ref-a', '--lamps')),
            ('cf-provia', (*english, '--lamps')),
        ], args.workers)
    elif args.stage == 'recipes':
        card = ('--media', built, '--recipe-card', 'reports/recipes/card1.json', '--lamps')
        c1 = text(select(1))
        batch([
            ('rec-c1', (*card, '--save-media', '--halt', '--drive', c1)),
            ('rec-ref', (*english, '--lamps', '--film', 15, '--drive', text(effects((1, 1, 3, 1, 2, 1))))),
            ('rec-none', card),
            ('rec-cancel', (*card, '--drive', text(tab(CUSTOM_TAB, SELECT_ROW) + [OK, 'ROW0', BACK, 'EXIT']))),
            ('rec-bad', (*card, '--drive', text(select(2)))),
            ('rec-bad-ref', (*english, '--lamps', '--film', 20)),
            ('rec-missing', (*card, '--drive', text(select(4)))),
            ('rec-missing-ref', (*english, '--lamps', '--film', 14)),
        ], args.workers)
        batch([('rec-boot', ('--media', OUT / 'rec-c1', '--lamps'))], 1)
    elif args.stage == 'icons':
        from .nested_menu_run import drive
        fn = tab(CUSTOM_TAB, 17) + [OK, 'ROW4', OK, 'ROW18', OK, 'EXIT', 'DOWN', 'DOWN', 'DOWN', 'SHOW', OK, 'SHOW']
        jobs = [(f'icon{slot}', (*media, '--lamps', '--drive', text(select(slot) + ['SHOW']))) for slot in SLOTS]
        jobs.append(('icon-fn', (*media, '--lamps', '--shots', 0, '--save-media', '--halt', '--drive', text(fn))))
        jobs.append(('icon-nested', (*english, '--lamps', '--drive', drive((2, 0, 3, 1, 2, 2)))))
        batch(jobs, args.workers)
        batch([('icon-boot', ('--media', OUT / 'icon-fn', '--lamps', '--drive', 'SHOW'))], 1)
    elif args.stage == 'final':
        from .nested_menu_run import drive
        jobs = [(f'final{slot}', (*media, '--lamps', '--drive', text(select(slot)))) for slot in SLOTS]
        jobs.append(('nested-all', (*english, '--lamps', '--drive', drive((2, 0, 3, 1, 2, 2)))))
        jobs.append(('film-q', (*english, '--shots', 0, '--drive', 'OPEN FILMROW EXE_M SHOW DOWN SHOW DOWN SHOW DISP_B DISP_B DISP_B DISP_B K_Q SHOW DISP_B')))
        batch(jobs, args.workers)
    elif args.stage == 'behavior':
        c1, c2 = text(select(1)), text(select(2))
        batch([
            ('round-trip', (*media, '--lamps', '--shots', 3, '--between', f'{c2}|{c1}', '--drive', c1)),
            ('select-cancel', (*media, '--lamps', '--drive', text(tab(CUSTOM_TAB, SELECT_ROW) + [OK, 'ROW2', BACK, 'EXIT']))),
            ('edit-cancel', (*media, '--lamps', '--drive', text(tab(CUSTOM_TAB, EDIT_ROW) + [OK, 'ROW0', OK, BACK, 'EXIT']))),
            ('quick', (*media, '--lamps', '--dial', '--drive', f'K_Q DIAL-1 SHOW {OK}')),
            ('no-recall', (*media, '--lamps')),
            ('fn', (*media, '--lamps', '--drive', text(tab(CUSTOM_TAB, 17) + [OK, OK, 'UP', OK, 'EXIT', 'FUNCTION', 'SHOW', 'ROW1', 'SHOW', OK]))),
            ('raw-jpeg', (*media, '--lamps', '--big-card', '--drive', 'OPEN FILMROW UP UP EXE_M DOWN DOWN EXE_M DISP_B DISP_B ' + c1)),
            ('bracket', (*media, '--lamps', '--face-empty', '--drive', f'{c1} DRIVE DOWN DOWN DOWN DOWN EXE_M')),
        ], args.workers)
    elif args.stage == 'cards':
        for kind in ('newest', 'both'):
            damaged(built, OUT / 'media' / kind, kind)
        full(built, OUT / 'media/full')
        c1 = text(select(1))
        batch([
            ('recover-newest', ('--media', OUT / 'media/newest', '--lamps')),
            ('damaged-both', ('--media', OUT / 'media/both', '--lamps', '--drive', c1)),
            ('other-card', (*media, '--card-from', ENGLISH, '--lamps', '--drive', c1)),
            ('no-card', (*media, '--no-card', '--shots', 0, '--drive', c1)),
            ('full-pair', ('--media', OUT / 'media/full', '--shots', 0, '--drive', text(effects((1, 0, 0, 0, 0, 0))))),
            ('v1-file', ('--media', 'reports/native2/persist-a', '--save-media', '--shots', 0, '--drive', text(effects((1, 0, 0, 1, 0, 0))))),
        ], args.workers)
        batch([('v1-boot', ('--media', OUT / 'v1-file', '--shots', 1))], 1)
    else:
        cuts = (0, 100_000, 300_000, 500_000, 600_000, 700_000, 800_000, 1_000_000, 2_000_000, 5_000_000)
        change = tab(EFFECTS_TAB, GRAIN_ROW) + [OK, 'ROW0', OK, 'ROW0']
        batch([(f'cut{c}', (*media, '--shots', 0, '--save-media', '--drive', text(change + [f'CUT{c}']))) for c in cuts], args.workers)
        batch([(f'boot-cut{c}', ('--media', OUT / f'cut{c}', '--lamps')) for c in cuts], args.workers)


if __name__ == '__main__':
    main()
