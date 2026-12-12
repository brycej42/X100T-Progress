# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 WB SHIFT across films (reports/m64_tools/runs.py stage wb; X100T_M64_WB_SHIFT.md). One full emulated boot of
build7 per film, --native, on the camera-side reference scene (test_chart.film_scene: gray steps, a ramp, the 18 color
patches including skin, sky and foliage, luma gratings, bright discs on black and mid-gray). Six recipes on the card,
all with the film, DR100 and DAYLIGHT white balance (fixed, so automatic white balance cannot absorb the shift), differ
only in WB SHIFT: (0, 0), R+6, R-6, B+6, B-6, R+6 B-6. Each is applied from the RECIPES list by native keys (the
mod writes the shift to stock's per-white-balance settings, 0x1b1/0x1b2 for DAYLIGHT) and one frame is shot after
each. Emulator only; no camera."""
import json
from pathlib import Path

from m49_tools.runs import recipes
from x100t_dev.custom_run import OUT, text

DEV = Path(__file__).resolve().parents[2]
CARDS = DEV / 'reports/m64-prov/cards'
SHIFTS = ((0, 0), (6, 0), (-6, 0), (0, 6), (0, -6), (6, -6))
# film label -> recipe film_simulation (stock controls first, then the added films, then a card film and ACROS)
FILMS = {'provia': 'Provia', 'astia': 'Astia', 'cchrome': 'Classic Chrome', 'eterna': 'Eterna', 'cneg': 'Classic Negative',
         'ebb': 'Eterna Bleach Bypass', 'nneg': 'Nostalgic Negative', 'reala': 'Reala Ace', 'card200': '200.JSN',
         'acros': 'Acros'}
CARD_FILM = {'FUJIMOD/FILMS/200.JSN': json.dumps(dict(name='Base classic-chrome', base='classic-chrome'), indent=1) + chr(10)}


def card(label):
    CARDS.mkdir(parents=True, exist_ok=True)
    spec = {'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
    for index, (red, blue) in enumerate(SHIFTS):
        body = dict(v=1, name=f'WB{index} {label}', film_simulation=FILMS[label], dynamic_range='DR100',
                    white_balance='Daylight', white_balance_red=red, white_balance_blue=blue, highlight=0, shadow=0,
                    color=0, sharpness=0, high_iso_nr=0)
        spec[f'FUJIMOD/RECIPES/WB{index}.JSN'] = json.dumps(body, indent=1) + chr(10)
    if label.startswith('card'):
        spec.update(CARD_FILM)
    path = CARDS / f'wb-{label}.json'
    path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def jobs(peek):
    out = []
    for label in FILMS:
        between = '|'.join(text(recipes(row)) for row in range(1, len(SHIFTS)))
        out.append((f'm64-w-{label}', ('--media', OUT / 'build7', '--film-scene', 0.67, '--recipe-card', card(label), *peek,
                                       '--shots', len(SHIFTS), '--drive', text(recipes(0)), '--between', between)))
    return out
