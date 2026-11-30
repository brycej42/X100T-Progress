# SPDX-License-Identifier: GPL-2.0-or-later
"""What the provisional charge bank is asked to do, and whether results depend on its values.

Records bus 1 traffic to address 10 during playback and shutdown. --values replaces the
borrowed zero defaults for a sensitivity run; those values are deliberately arbitrary and
are not a hardware claim. Run with fork_env.sh.
"""
import argparse
from dataclasses import replace
import json
from pathlib import Path

from emulator.boards.profile import freeze, thaw
from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles
from tools.emulator.prepare.exr2 import MmioWindow

from . import power_cycle, rec_film, two_boot
from .film_capture import patch_scene, shoot
from .film_processing_run import CARD, NAND
from .first_start import hold, modes
from .rec_film import Rec

BUS1 = (0xfff85000, 0xfff85100)
TRANSMIT = 0xfff85044
RECEIVE = 0xfff85048


def decode(rows):
    """Group bus 1 traffic into transfers addressed to 0x14 or 0x15."""
    transfers, current = [], None
    for row in rows:
        if row.address == TRANSMIT and row.operation.value == 'write':
            if row.value in (0x14, 0x15):
                current = dict(direction='read' if row.value & 1 else 'write', pc=hex(row.pc), bytes=[])
                transfers.append(current)
            elif row.value in (0x60, 0x61, 0xe4, 0xe5):
                current = None
            elif current is not None:
                current['bytes'].append(hex(row.value))
    return transfers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--values', default='{}')
    parser.add_argument('--shutdown', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    overrides = {int(k, 0): v for k, v in json.loads(args.values).items()}
    real = power_cycle.with_charge_bank

    def profile_with_values(profile):
        profile = real(profile)
        board = thaw(profile.board)
        replies = board['service_controllers']['control_bus1']['replies']
        replies['register_values'] = [[r, overrides.get(r - power_cycle.CHARGE_BANK, v)] for r, v in replies['register_values']]
        return replace(profile, board=freeze(board))

    power_cycle.with_charge_bank = profile_with_values
    rec = power_cycle.start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    report = dict(values=args.values, failure=None)
    try:
        board.run(150_000_000)
        shoot(rec)
        board.begin_mmio_watch((MmioWindow(*BUS1),), limit=400_000)
        rec.tap('K_PLAY', 4)
        report['playback'] = {k: v for k, v in rec.capture('play').items() if k in ('ui', 'system', 'fsim', 'main', 'panel')}
        rows = board.end_mmio_watch()
        report['playback_transfers'] = decode(rows)
        rec.tap('K_PLAY', 3)
        report['after_playback'] = modes(board)
        if args.shutdown:
            board.begin_mmio_watch((MmioWindow(*BUS1),), limit=400_000)
            report['halt'] = power_cycle.run_to_halt(rec)
            try:
                report['shutdown_transfers'] = decode(board.end_mmio_watch())
            except Exception as error:
                report['shutdown_watch_error'] = str(error)[:200]
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:400]}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: v for k, v in report.items() if k not in ('playback_transfers', 'shutdown_transfers')}, default=str)[:700])
    print(report.get('playback_transfers'))
    print(report.get('shutdown_transfers'))


if __name__ == '__main__':
    main()
