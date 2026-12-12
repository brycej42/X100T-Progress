# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 UPDATE RECIPE runs (reports/m64_tools/runs.py stages update, update-b; X100T_M64_RECIPE_UPDATE.md). Full
emulated boots of build7, --native, on the M49 library card (A_PROV 0, B_CC 1 = C2, ..., H_ALL 8 = C5, U_CAFE 9). The
live settings are changed by native keys (ETERNA, grain STRONG SMALL, Color Chrome WEAK, clarity -2, MONOCHROMATIC
COLOR +5 -3), then SHOOTING MENU 6 > UPDATE RECIPE > a recipe > OK on OK, CANCEL or BACK. Emulator only; no camera."""
from pathlib import Path

from m47_tools.runs import keys
from m49_tools.runs import recipes
from x100t_dev.custom_run import BACK, CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY, OK, OUT, UPDATE_ROW, mono_color, select, tab, text

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'
PEEK = ('--peek', DEV / 'reports/m64_tools/peek-update.json')
LIVE = (2, 0, 0, 0, 1, 0, 0, 7)          # grain STRONG SMALL, Color Chrome WEAK, clarity -2 (stored 7)
BASE = ('--media', OUT / 'build7', '--chart', '--recipe-card', LIBRARY, *PEEK)
KEPT = ('--save-media', '--halt')


def change():
    """The live settings every update run starts from (and its manual twin shoots)."""
    return keys(LIVE, film=14).split() + mono_color(5, -3, row=CREATIVE_ROW)


def update(position, end='ok'):
    """UPDATE RECIPE: the recipe at position, then OK on OK, OK on CANCEL, or BACK; out of the menu."""
    finish = {'ok': ['UP', OK], 'cancel': [OK], 'back': [BACK]}[end]
    return tab(5, UPDATE_ROW) + [OK, f'ROW{position}', 'SHOW', OK, 'SHOW'] + finish + ['SHOW', BACK, 'EXIT', 'WAIT2']


def jobs():
    return [('m64-u-manual', (*BASE, '--drive', text(change()))),
            ('m64-u-update', (*BASE, *KEPT, '--drive', text(change() + update(0) + recipes()))),
            # C2 names B_CC: after its update, other settings (A_PROV applied from the list), then C2 recalled from stock's
            # custom slot. (A first pass used keys(film=0) here; its FILMROW step found the menu reopened on SHOOTING 6,
            # where there is no film row, and the run stopped before any shot.)
            ('m64-u-fav', (*BASE, *KEPT, '--drive', text(change() + update(1) + recipes(0) + select(2)))),
            ('m64-u-cancel', (*BASE, *KEPT, '--drive', text(change() + update(0, 'cancel') + recipes()))),
            ('m64-u-back', (*BASE, *KEPT, '--drive', text(change() + update(0, 'back') + recipes()))),
            # no card: no library, so the manage rows are not listed and row 38 is CREATIVE EFFECTS. (A first pass,
            # m64-u-nocard-pass1, ejected the card mid-run: the emulated camera's supply then turns off, as M50 found.)
            ('m64-u-nocard', (*BASE, '--no-card', '--shots', 0, '--drive',
                              text(tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', BACK, 'SHOW', 'EXIT']))),
            # a card whose multi-block writes fail (the emulator's data fault, injected before the load): creating
            # UPDATE.BAK fails, so the recipe is never opened for writing. A write-protected card cannot be used: locked at
            # boot it keeps stock's menu from opening (m50-save-locked, m64-u-locked-pass1); locked after boot (LOCK) the
            # emulator refuses stock's CMD25 to it as unmodeled (m64-u-locked-pass2).
            ('m64-u-locked', (*BASE, '--card-fault', DEV / 'reports/m64-prov/cards/write-fault.json', '--shots', 0,
                              '--drive', text(change() + update(0))))]


def jobs_b():
    """The updated card booted cold: A_PROV applied from the list must give the same picture as the live settings."""
    return [('m64-u-update-b', ('--media', RUNS / 'm64-u-update', '--chart', *PEEK, '--drive', text(recipes(0))))]
