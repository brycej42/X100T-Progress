# SPDX-License-Identifier: GPL-2.0-or-later
"""In UI 3 / system 1, select films natively and record frames and parameter words.

Emulator only. Starts from a saved NAND and packet that stock code produced in
two_boot.py. The scene is a declared synthetic input. Strict, no patches.
"""
import argparse
import hashlib
import json
from pathlib import Path

from emulator import film_stage
import numpy as np
from tools import firmware_registry as registry
from tools.bringup.physical_keys import PhysicalKeyTransport
from tools.bringup.reference_inputs import firmware_document
from tools.emulator.prepare.exr2 import MmioWindow

from .boot_probe import FIRMWARE, SHADOW, SHADOW_BYTES, build
from .first_start import hold, modes
from .two_boot import JAKE_RECORDED_PACKET, bars, second_boot

PANEL = 1
FILM_ROW = 5
BANK = (0xfff19000, 0xfff1a000)


class Rec:
    def __init__(self, nand, output, card=False, capture=0, scene=None):
        first, profile = build()
        first.close()
        self.board = second_boot(JAKE_RECORDED_PACKET, nand, profile, scene or bars(), card, capture)
        self.keys = PhysicalKeyTransport(self.board, firmware_document(registry.load(FIRMWARE)),
                                         instruction_limit=200_000_000_000)
        self.output = output
        self.document = firmware_document(registry.load(FIRMWARE))
        self.menu_active = self.document['facts']['remote_menu']['value']['menu_active_address']

    def open_menu(self):
        """MENU/OK first dismisses the unformatted-card warning; press until stock reports a menu."""
        for _ in range(5):
            self.tap('EXE_M', 1.5)
            if self.board.inspect_memory(self.menu_active, 1)[0]:
                return
            self.tap('DISP_B', 1.5)
        raise RuntimeError('Stock menu did not open')

    def tap(self, key, settle=0.8):
        self.keys.set_key(key, True)
        hold(self.board, 0.15)
        self.keys.set_key(key, False)
        hold(self.board, settle)

    def capture(self, name):
        row = dict(name=name, **modes(self.board))
        for label, query in (('panel', self.board.scanout), ('main', self.board.scanout_main)):
            frame = query(PANEL, png=True)
            if frame is None or frame.rgb is None:
                row[label] = None
                continue
            (self.output / f'{name}-{label}.png').write_bytes(frame.png)
            pixels = frame.rgb.astype(float)
            row[label] = dict(sha256=hashlib.sha256(frame.rgb.tobytes()).hexdigest()[:16], shape=list(frame.rgb.shape),
                              mean=[round(v, 2) for v in pixels.mean((0, 1))],
                              chroma=round(float((pixels.max(2) - pixels.min(2)).mean()), 2))
        shadow = bytes(self.board.inspect_memory(SHADOW, SHADOW_BYTES))
        row['words'] = {hex(k): hex(v) for k, v in sorted(film_stage.registers_from_shadow(shadow).items())}
        return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nand', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = Rec(args.nand.read_bytes(), args.output)
    board, rows, failure = rec.board, [], None
    try:
        board.run(150_000_000)
        rows.append(rec.capture('provia'))
        rec.open_menu()
        for _ in range(FILM_ROW):
            rec.tap('DOWN')
        rec.capture('menu')
        board.begin_mmio_watch((MmioWindow(*BANK),), limit=400_000)
        rec.tap('EXE_M')
        rec.tap('DOWN')
        rec.tap('EXE_M')
        for _ in range(2):
            if board.inspect_memory(rec.menu_active, 1)[0]:
                rec.tap('DISP_B')
        hold(board, 3)
        writes = [row for row in board.end_mmio_watch() if row.operation.value == 'write']
        row = rec.capture('velvia')
        row['bank_writes'] = [dict(address=hex(item.address), value=hex(item.value), pc=hex(item.pc)) for item in writes]
        rows.append(row)
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
    (args.output / 'rec-film.json').write_text(json.dumps(dict(rows=rows, failure=failure), indent=1))
    for row in rows:
        print({key: value for key, value in row.items() if key not in ('words', 'bank_writes')})
    print('failure', failure, 'bank writes', len(rows[-1].get('bank_writes', [])) if rows else 0)


if __name__ == '__main__':
    main()
