# SPDX-License-Identifier: GPL-2.0-or-later
"""M48 FILM EFFECTS RESET key sequences for x100t_dev.still_effects --drive. Emulator only."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from x100t_dev.custom_run import BACK, EFFECTS_TAB, FILM_EFFECTS_ROW, OK, effects, tab  # noqa: E402

RESET_ROW = 5
VALUES = (2, 1, 4, 0, 2, 2, 2, 3)     # run m48-all-effects' values: every effect but halation color off its default


def open_reset():
    """From the shooting screen: the FILM EFFECTS page, RESET, its FILM EFFECTS RESET choice: the confirmation."""
    return tab(EFFECTS_TAB, FILM_EFFECTS_ROW) + [OK, f'ROW{RESET_ROW}', OK, OK]


def cancel():
    """The dialog opens on CANCEL; OK there returns to the choice list, as stock's confirmation does."""
    return open_reset() + ['SHOW', OK, 'SHOW', BACK, 'SHOW', BACK, 'EXIT']


def back():
    """BACK inside the dialog, then BACK out of the choice list and the page."""
    return open_reset() + ['SHOW', BACK, 'SHOW', BACK, 'SHOW', BACK, 'EXIT']


def confirm():
    """UP to OK, OK: the effects reset and the choice list returns; BACK shows the page's refreshed values."""
    return open_reset() + ['SHOW', 'UP', 'SHOW', OK, 'SHOW', BACK, 'SHOW', BACK, 'EXIT']


def pages():
    """Show the page and both nested pages, for the values after a reset."""
    return tab(EFFECTS_TAB, FILM_EFFECTS_ROW) + [OK, 'SHOW', 'ROW0', OK, 'SHOW', BACK, 'ROW1', OK, 'SHOW', BACK, BACK, 'EXIT']


def stock_reset():
    """SET-UP 1 > RESET > SHOOTING MENU RESET, OK in stock's confirmation (M47 route: ROW5 then DOWN for SET-UP 1)."""
    return ['OPEN', 'LEFT', 'ROW5', 'DOWN', 'RIGHT', 'ROW3', OK, OK, 'SHOW', 'UP', OK, 'SHOW', 'EXIT']
