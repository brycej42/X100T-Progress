# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 3 run plan: the custom-setting slot list's icons (EDIT/SAVE and SELECT), observed at stock's lookup return
and draw call (WATCH_ROWS/WATCH_END, read only), in every scenario of the brief. Run once before the mod fix with
prefix m38-pre- and once after with m38-. Mod loaded; emulator only; no camera.

Usage: python reports/m38_tools/icon_runs.py PREFIX"""
import sys

sys.path.insert(0, 'src')
from x100t_dev.custom_run import OUT, batch, text

M37, M38 = 'reports/m37-prov/cards/', 'reports/m38-prov/cards/'
W = ('--media', OUT / 'build7', '--lamps')
LIST = ['OPEN', 'LEFT', 'ROW2', 'RIGHT', 'ROW16', 'WATCH_ROWS', 'EXE_M', 'WAIT1', 'WATCH_END', 'SHOW']
SELECT_LIST = ['OPEN', 'LEFT', 'ROW2', 'RIGHT', 'ROW15', 'WATCH_ROWS', 'EXE_M', 'WAIT1', 'WATCH_END', 'SHOW']
OUT_OF_LIST = ['DISP_B', 'WAIT1', 'EXIT', 'WAIT1']
C1_PICKER = ['ROW0', 'EXE_M', 'WAIT1', 'SLOTS', 'DOWN', 'DOWN', 'DOWN', 'WAIT1', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS']
BACK_TO_LIST = ['WATCH_ROWS', 'DISP_B', 'WAIT1', 'WATCH_END', 'SHOW', 'SLOTS']
RECALL_C1 = ['ROW0', 'EXE_M', 'WAIT1', 'EXIT', 'WAIT1', 'SLOTS', 'STATE']
SAVE = ['DISP_B', 'WAIT1', 'SHOW', 'SLOTS', 'UP', 'WAIT1', 'SHOW', 'WATCH_ROWS', 'EXE_M', 'WAIT1', 'WATCH_END', 'SHOW', 'SLOTS']
ICONS = ['SLOTS'] + LIST + OUT_OF_LIST + SELECT_LIST + OUT_OF_LIST + ['SLOTS']
# Recall C7 (ASTIA) first, so the hidden film is stored in C1 but not the live film (a live hidden film keeps its row).
AWAY = ['SLOTS', 'OPEN', 'LEFT', 'ROW2', 'RIGHT', 'ROW15', 'EXE_M', 'ROW6', 'EXE_M', 'WAIT1', 'EXIT', 'WAIT1', 'SLOTS']


def jobs(p):
    ok = ['SLOTS'] + LIST + C1_PICKER + ['EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + BACK_TO_LIST + OUT_OF_LIST + SELECT_LIST + RECALL_C1
    cancel = ['SLOTS'] + LIST + C1_PICKER + ['DISP_B', 'WAIT1', 'SHOW', 'SLOTS'] + BACK_TO_LIST + OUT_OF_LIST
    change = ['SLOTS'] + LIST + C1_PICKER + ['UP', 'WAIT1', 'SHOW', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + SAVE + OUT_OF_LIST
    p5 = OUT / 'm37-p5-c7-card202'
    return [
        [(p + 'hidden-velvia-ok', (*W, '--recipe-card', M37 + 'norecipe-hide-velvia.json', '--drive', text(ok), '--halt', '--save-media')),
         (p + 'hidden-velvia-cancel', (*W, '--recipe-card', M37 + 'norecipe-hide-velvia.json', '--drive', text(cancel)))],
        [(p + 'visible-velvia', (*W, '--recipe-card', M37 + 'norecipe-unhidden.json', '--drive', text(ICONS))),
         (p + 'hidden-velvia-change-save', (*W, '--recipe-card', M37 + 'norecipe-hide-velvia.json', '--drive', text(change)))],
        [(p + 'hidden-velvia-restart', ('--media', OUT / (p + 'hidden-velvia-ok'), '--lamps', '--drive', text(AWAY + ICONS))),
         (p + 'hidden-provia', ('--media', OUT / 'm37-p3c-change-control-halt', '--lamps', '--recipe-card', M38 + 'norecipe-hide-provia.json',
                                '--drive', text(AWAY + ICONS)))],
        [(p + 'all-hidden', (*W, '--recipe-card', M37 + 'norecipe-allhidden.json', '--drive', text(ICONS))),
         (p + 'hidden-202-c7', ('--media', p5, '--lamps', '--recipe-card', M37 + 'norecipe-hide-202.json', '--drive', text(ICONS)))],
        [(p + 'visible-202-c7', ('--media', p5, '--lamps', '--recipe-card', M37 + 'norecipe-unhidden.json', '--drive', text(ICONS))),
         (p + 'invalid-202-c7', ('--media', p5, '--lamps', '--recipe-card', M38 + 'norecipe-no202.json', '--drive', text(ICONS)))],
    ]


def main():
    for group in jobs(sys.argv[1]):
        batch(group, 2)


if __name__ == '__main__':
    main()
