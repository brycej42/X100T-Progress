# SPDX-License-Identifier: GPL-2.0-or-later
"""Find the stored film byte: RAM profile image, then the same bytes in saved NAND.

The RAM dumps come from cold starts without the adapter. Only offsets that hold the film
value in both profile images are used. Reports where each saved medium holds which value.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / '.tools/x100t-dev/reports'
OUTPUT = BASE / 'persist/storage-location.json'
IMAGES = (0xd05613, 0xd06613)
WINDOW = 48
SIZE = 134217728


def locate():
    velvia = (BASE / 'persist/dumpb-velvia/ram.bin').read_bytes()
    eterna = (BASE / 'persist/dumpb-eterna/ram.bin').read_bytes()
    a, b = np.frombuffer(velvia, np.uint8), np.frombuffer(eterna, np.uint8)
    candidates = [int(i) for i in np.where((a == 3) & (b == 14))[0]]
    address = IMAGES[0]
    before, after = eterna[address - WINDOW:address], eterna[address + 1:address + 1 + WINDOW]
    from .boot_probe import build
    board, _ = build()
    media = {}
    for name in ('eterna', 'velvia', 'film-15', 'film-16', 'film-17', 'film-18', 'film-19', 'film-20', 'film-21',
                 'later-save', 'interrupt-1', 'interrupt-2', 'interrupt-3', 'interrupt-4'):
        path = BASE / 'shutdown' / name / 'nand.bin'
        if not path.exists():
            continue
        board.nand.restore(path.read_bytes())
        data = b''.join(bytes(board.nand.medium().read(start, 1 << 25)) for start in range(0, SIZE, 1 << 25))
        found, at = [], data.find(before)
        while at >= 0:
            value = data[at + WINDOW]
            if data[at + WINDOW + 1:at + WINDOW + 1 + 8] == after[:8]:
                found.append((at + WINDOW, value))
            at = data.find(before, at + 1)
        media[name] = [[hex(offset), value] for offset, value in found]
    board.close()
    return dict(ram_candidates=[hex(c) for c in candidates], images=[hex(a) for a in IMAGES], media=media)


def main():
    result = locate()
    OUTPUT.write_text(json.dumps(result, indent=1))
    print(result['ram_candidates'])
    for name, rows in result['media'].items():
        print(name, rows[:8], len(rows))


if __name__ == '__main__':
    main()
