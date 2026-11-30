# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 Gate 1 run plan (emulator only; mod loaded; SLOTS reads stock profile bytes by inspection). Batches run two at a
time; later batches boot from media saved by earlier ones. No camera."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, 'src')
from x100t_dev.custom_run import OUT, batch, select, text

W = ('--media', OUT / 'build7', '--lamps')
CARDS = 'reports/m37-prov/cards/'
EDIT = lambda slot_row: ['SLOTS', 'OPEN', 'LEFT', 'ROW2', 'RIGHT', 'ROW16', 'EXE_M', 'WAIT1', f'ROW{slot_row}', 'EXE_M', 'WAIT1', 'SLOTS',
                         'DOWN', 'DOWN', 'DOWN', 'WAIT1', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS']
LEAVE = ['DISP_B', 'WAIT1', 'SHOW', 'SLOTS', 'DISP_B', 'WAIT1', 'SHOW', 'DISP_B', 'WAIT1', 'EXIT', 'WAIT1', 'SLOTS']
PICK = ['OPEN', 'FILMROW', 'EXE_M', 'WAIT1', 'SHOW', 'STATE', 'DISP_B', 'EXIT']
# After a real change, BACK raises SAVE CUSTOM SETTING ("CUSTOM n SET OK?", cursor on CANCEL; m37-c1-change). UP selects
# OK, which commits the edit to the slot. SLOTS is read before and after the commit.
LEAVE_SAVE = ['DISP_B', 'WAIT1', 'SHOW', 'SLOTS', 'UP', 'WAIT1', 'SHOW', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS',
              'DISP_B', 'WAIT1', 'SHOW', 'DISP_B', 'WAIT1', 'EXIT', 'WAIT1', 'SLOTS']


def recall(slot):
    return select(slot) + ['WAIT1', 'SLOTS'] + PICK


def main():
    ok = EDIT(0) + ['EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + LEAVE + recall(1)
    change = EDIT(0) + ['UP', 'WAIT1', 'SHOW', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + LEAVE_SAVE + recall(1)
    batch([('m37-p1-hidden-ok', (*W, '--recipe-card', CARDS + 'norecipe-hide-velvia.json', '--drive', text(ok), '--halt', '--save-media')),
           ('m37-p3-change-provia', (*W, '--recipe-card', CARDS + 'norecipe-hide-velvia.json', '--drive', text(change), '--halt', '--save-media'))], 2)
    restart = ['SLOTS'] + PICK + recall(1)
    batch([('m37-p2-restart', ('--media', OUT / 'm37-p1-hidden-ok', '--lamps', '--drive', text(restart))),
           ('m37-p4-restart', ('--media', OUT / 'm37-p3-change-provia', '--lamps', '--drive', text(restart)))], 2)
    to202 = EDIT(6) + ['DOWN'] * 20 + ['WAIT1', 'SHOW', 'EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + LEAVE_SAVE
    allhidden = EDIT(0) + ['DISP_B', 'WAIT1', 'SLOTS'] + LEAVE + PICK
    batch([('m37-p5-c7-card202', (*W, '--recipe-card', CARDS + 'norecipe-unhidden.json', '--drive', text(to202), '--halt', '--save-media')),
           ('m37-allhidden-c1', (*W, '--recipe-card', CARDS + 'norecipe-allhidden.json', '--drive', text(allhidden)))], 2)
    hidden202 = EDIT(6) + ['EXE_M', 'WAIT1', 'SHOW', 'SLOTS'] + LEAVE + recall(7)
    nohidden = EDIT(0) + ['DISP_B', 'WAIT1', 'SLOTS'] + LEAVE + PICK
    batch([('m37-p6-hidden-card202', ('--media', OUT / 'm37-p5-c7-card202', '--lamps', '--recipe-card', CARDS + 'norecipe-hide-202.json',
                                      '--drive', text(hidden202))),
           ('m37-nohidden-c1', (*W, '--recipe-card', CARDS + 'norecipe-unhidden.json', '--drive', text(nohidden)))], 2)
    procs = [subprocess.Popen([sys.executable, 'reports/m37_tools/flash_trace.py', '--output', 'reports/m37-prov/flash-trace'],
                              stdout=open('reports/m37-prov/flash-trace.out', 'w'), stderr=subprocess.STDOUT),
             subprocess.Popen([sys.executable, 'reports/m37_tools/movie_fn1.py', '--output', 'reports/m37-prov/movie-fn1'],
                              stdout=open('reports/m37-prov/movie-fn1.out', 'w'), stderr=subprocess.STDOUT)]
    for p in procs:
        print('stock session exit', p.wait(), flush=True)


if __name__ == '__main__':
    main()
