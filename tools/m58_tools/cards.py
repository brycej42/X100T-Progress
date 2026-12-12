# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 lifecycle cards: copies of kept emulator media, changed one way on the card image only (m57_tools.cards helpers).
The originals are never written. Disposable emulator card images; no camera.

  fxsets-both   M57's saved migrated card (m57-m-m56-save: FXSETS written, EFFECTS files as M56 left them) with both
                FXSETS records damaged: which file wins when format 3 files exist but neither is valid
"""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m57_tools import cards as m57  # noqa: E402

OUT = DEV / 'reports/m58-prov/cards'


def prepare():
    m57.OUT = OUT
    source = m57.RUNS / 'm57-m-m56-save'
    return {'fxsets-both': m57.copy(source, 'fxsets-both', m57.damage(b'FXST', 'both'))}


if __name__ == '__main__':
    for key, path in prepare().items():
        print(key, (path / 'change.json').read_text())
