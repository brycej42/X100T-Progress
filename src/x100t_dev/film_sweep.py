# SPDX-License-Identifier: GPL-2.0-or-later
"""Select each stock film through the native X100T menu and record what stock code does.

Emulator only. Strict execution, native ADC keys, no patches or stubs. Memory reads
are passive observations between run slices; none of them drives the hardware.
"""
import argparse
import hashlib
import json
from pathlib import Path

from emulator import film_stage
from PIL import Image
from tools import firmware_registry as registry
from tools.bringup.physical_keys import PhysicalKeyTransport
from tools.bringup.reference_inputs import firmware_document
from tools.emulator.prepare.exr2 import MmioWindow

from .boot_probe import FIRMWARE, FSIM, SHADOW, SHADOW_BYTES, build
from .first_start import hold, modes

LIVE_STATE_BYTE = 0x0162d7ed
BANK = (0xfff19000, 0xfff1a000)
FIRST_START_KEYS = ('DISP_B', 'EXE_M', 'EXE_M')
FILM_ROW = 5
RESTORE_SECONDS = 3


class Session:
    def __init__(self, output):
        self.board, self.profile = build()
        self.document = firmware_document(registry.load(FIRMWARE))
        self.keys = PhysicalKeyTransport(self.board, self.document, instruction_limit=200_000_000_000)
        self.output = output

    def tap(self, key, settle=0.8):
        self.keys.set_key(key, True)
        hold(self.board, 0.15)
        self.keys.set_key(key, False)
        hold(self.board, settle)

    def to_rec(self):
        hold(self.board, 40)
        for key in FIRST_START_KEYS:
            self.tap(key, 2)
        hold(self.board, RESTORE_SECONDS)

    def screen(self, name):
        frame = self.document['facts']['framebuffer']['value']
        size = (frame['width'], frame['height'])
        raw = bytes(self.board.inspect_memory(frame['address'], size[0] * size[1] * 4))
        Image.frombuffer('RGBA', size, raw, 'raw', 'BGRA', 0, 1).convert('RGB').save(self.output / f'{name}.png')

    def record(self):
        shadow = bytes(self.board.inspect_memory(SHADOW, SHADOW_BYTES))
        words = film_stage.registers_from_shadow(shadow)
        return dict(modes(self.board), live_byte=self.board.inspect_memory(LIVE_STATE_BYTE, 1)[0],
                    shadow_sha256=hashlib.sha256(shadow).hexdigest(),
                    words={hex(offset): hex(value) for offset, value in sorted(words.items())})


def sweep(session, films):
    board, rows = session.board, []
    session.to_rec()
    rows.append(dict(session.record(), picker_index=0, bank_writes=[]))
    session.tap('EXE_M')
    for _ in range(FILM_ROW):
        session.tap('DOWN')
    for index in range(1, films):
        board.begin_mmio_watch((MmioWindow(*BANK),), limit=400_000)
        session.tap('EXE_M')
        session.tap('DOWN')
        session.screen(f'picker-{index:02d}')
        session.tap('EXE_M')
        session.tap('DISP_B')
        session.tap('DISP_B')
        hold(board, RESTORE_SECONDS)
        writes = [row for row in board.end_mmio_watch() if row.operation.value == 'write']
        rows.append(dict(session.record(), picker_index=index, bank_write_count=len(writes),
                         bank_write_pcs=sorted({hex(row.pc) for row in writes})))
        print(json.dumps({key: value for key, value in rows[-1].items() if key != 'words'}), flush=True)
        session.tap('EXE_M')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--films', type=int, default=11)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    session = Session(args.output)
    report = dict(firmware=FIRMWARE, mode='strict', profile_sha256=session.profile.profile_sha256,
                  storage='erased; cfgdata built by stock firmware', rows=[], failure=None)
    try:
        report['rows'] = sweep(session, args.films)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {error}'
        print('FAILED', report['failure'][:300], flush=True)
    (args.output / 'film-sweep.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
