# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock power-off from REC, through Jake's strict_rec.power_off with a local X100T recipe.

The recipe holds only located facts: the halt, its routine's bytes and the OFF input.
Emulator only. A refusal is the result.
"""
import argparse
import hashlib
import json
from pathlib import Path

from tools import firmware_registry as registry
from tools.bringup.reference_inputs import firmware_document
from tools.bringup.strict_rec import power_off

from .boot_probe import FIRMWARE
from .film_processing_run import NAND
from .first_start import modes
from .stock_image import load

DEV = Path(__file__).resolve().parents[2]
RECIPE = DEV / 'reports/shutdown/x100t-111-rec-shutdown.local.json'
ENTRY, STOP = 0x11de6b0, 0x11de77c
SIZE = 0x11de780 - ENTRY


def write_recipe():
    entry = registry.load(FIRMWARE)
    code = load(FIRMWARE).read(ENTRY, SIZE)
    recipe = dict(schema=1, execution_scope='emulator-only', firmware_id=FIRMWARE,
                  source_sha256=entry['source']['sha256'], poweroff_pc=hex(STOP),
                  off_inputs=dict(mcu_status=1, basis='Local X100T OFF input, assumed from the X70 R60 bit 0 and unmeasured'),
                  shutdown_instructions=600_000_000)
    RECIPE.parent.mkdir(parents=True, exist_ok=True)
    RECIPE.write_text(json.dumps(recipe, indent=1))
    return RECIPE


def main():
    from .film_capture import patch_scene
    from .film_menu_paths import start
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec, _ = start(NAND.read_bytes(), args.output, install=False)
    document = firmware_document(registry.load(FIRMWARE))
    report = dict(before=modes(rec.board), failure=None)
    seen = []

    def progress(board):
        row = modes(board)
        if not seen or seen[-1][1:] != (row['ui'], row['system']):
            seen.append((row['instructions'], row['ui'], row['system']))

    try:
        report['result'] = power_off(rec.board, document, write_recipe(), on_progress=progress, instruction_limit=600_000_000)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:600]}'
        report['board_failure'] = str(rec.board.failure)[:600]
    report['modes'] = seen
    (args.output / 'run.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps(report, indent=0, default=str)[:1800])


if __name__ == '__main__':
    main()
