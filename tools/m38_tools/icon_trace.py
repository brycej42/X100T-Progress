# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 1: reproduce the EDIT/SAVE slot-list icon and watch which stock code reads the mod's picker tables
(children and records) while the list is drawn: on first open, and on return from the C1 edit page. Hidden Velvia
against visible Velvia, both with no recipes; and the SELECT CUSTOM SETTING list with Velvia hidden. Read-only watch (WATCH_ROWS/WATCH_END); emulator only; no camera."""
import sys

sys.path.insert(0, 'src')
from x100t_dev.custom_run import OUT, batch, text

W = ('--media', OUT / 'build7', '--lamps')
CARDS = 'reports/m37-prov/cards/'
TRACE = ['SLOTS', 'OPEN', 'LEFT', 'ROW2', 'RIGHT', 'ROW16', 'WATCH_ROWS', 'EXE_M', 'WAIT1', 'WATCH_END', 'SHOW',
         'ROW0', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS', 'WATCH_ROWS', 'DISP_B', 'WAIT1', 'WATCH_END', 'SHOW', 'SLOTS',
         'DISP_B', 'WAIT1', 'EXIT', 'WAIT1', 'SLOTS']
SELECT = ['SLOTS', 'OPEN', 'LEFT', 'ROW2', 'RIGHT', 'ROW15', 'WATCH_ROWS', 'EXE_M', 'WAIT1', 'WATCH_END', 'SHOW', 'DISP_B', 'WAIT1',
          'EXIT', 'WAIT1', 'SLOTS']


def main():
    batch([('m38-trace-hidden-velvia', (*W, '--recipe-card', CARDS + 'norecipe-hide-velvia.json', '--drive', text(TRACE))),
           ('m38-trace-visible-velvia', (*W, '--recipe-card', CARDS + 'norecipe-unhidden.json', '--drive', text(TRACE)))], 2)
    batch([('m38-trace-select-hidden-velvia', (*W, '--recipe-card', CARDS + 'norecipe-hide-velvia.json', '--drive', text(SELECT)))], 1)


if __name__ == '__main__':
    main()
