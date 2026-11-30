# SPDX-License-Identifier: GPL-2.0-or-later
"""Cold strict X100T boot through the repository's factory, with a recorded trace.

No patches, stubs, USB or camera. Observation is passive memory reads between
run slices; nothing read here drives the emulated hardware.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time

from emulator.boards.boot_profile import resolve_boot
from emulator.browser_factory import make_board
from tools.bringup.emulator_target import RECIPES
from tools.emulator.prepare.run_configuration import option_preset

FIRMWARE = 'x100t-111'
FSIM = 0x00ca278c
SHADOW, SHADOW_BYTES = 0x01532734, 0x180


def build(instructions_per_tick=None):
    recipe = RECIPES[FIRMWARE]
    options = dict(option_preset(recipe.option_overlay_id, private=recipe.private_options), clock_seconds_2000=0)
    if instructions_per_tick:
        options['instructions_per_tick'] = instructions_per_tick
    profile = resolve_boot(FIRMWARE, configuration_id=recipe.configuration_id, overlays=recipe.overlays,
                           private_overlays=recipe.private_overlays)
    if 'control_bus1' in profile.board.get('service_controllers', {}):
        options.pop('secondary_bus_profile', None)
    board = make_board(firmware_profile=profile, discovery=False, **options)
    board.quantum = options.get('quantum', 1000)
    return board, profile


def sample(board, facts):
    u32 = lambda address: int.from_bytes(board.inspect_memory(address, 4), 'little')
    shadow = board.inspect_memory(SHADOW, SHADOW_BYTES)
    scanout = board.scanout_state()
    return dict(instructions=board.instructions, ticks=board.virtual_ticks,
                ui_mode=u32(facts['ui_mode']['value']) & 0xff, fsim=u32(FSIM),
                shadow_sha256=hashlib.sha256(bytes(shadow)).hexdigest()[:16],
                shadow_nonzero=sum(1 for byte in shadow if byte),
                scanout_active=bool(scanout.get('active')) if isinstance(scanout, dict) else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=300_000_000)
    parser.add_argument('--slice', type=int, default=10_000_000)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    facts = json.loads(Path('firmware/x100t/1.11/facts.json').read_text())['facts']
    board, profile = build()
    report = dict(firmware=FIRMWARE, mode='strict', profile_sha256=profile.profile_sha256, samples=[], failure=None)
    started = time.time()
    try:
        while board.instructions < args.limit:
            board.run(args.slice)
            report['samples'].append(dict(sample(board, facts), seconds=round(time.time() - started, 1)))
            print(json.dumps(report['samples'][-1]), flush=True)
            (args.output / 'trace.json').write_text(json.dumps(report, indent=1))
    except Exception as error:  # A refusal is the result; keep the partial trace.
        report['failure'] = f'{type(error).__name__}: {error}'
        report['board_failure'] = str(getattr(board, 'failure', None))
        print('FAILED', report['failure'], report['board_failure'], flush=True)
    (args.output / 'trace.json').write_text(json.dumps(report, indent=1))
    try:
        frame = board.scanout(png=True)
        image = frame.get('png') if isinstance(frame, dict) else getattr(frame, 'png', None)
        if image:
            (args.output / 'scanout.png').write_bytes(bytes(image))
    except Exception as error:
        print('no scanout', error, flush=True)


if __name__ == '__main__':
    main()
