# SPDX-License-Identifier: GPL-2.0-or-later
"""X100T first start, then a cold restart from what stock code persisted.

Retained across the restart: the guest-written NAND and the MCU packet stock code
sent over the serial controller. CPU, RAM and device state reset. No checkpoint,
patch or firmware RAM setting is restored. Emulator only.
"""
import os
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path

from emulator.boards.profile import freeze, thaw
from emulator.browser_factory import make_board
from PIL import Image
from tools import firmware_registry as registry
from tools.bringup.physical_keys import PhysicalKeyTransport
from tools.bringup.reference_inputs import firmware_document
from tools.bringup.strict_rec import persistent_packet
from tools.bringup.emulator_target import RECIPES
from tools.emulator.prepare.run_configuration import option_preset
from tools.emulator.prepare.storage_factory import BLANK_SDHC_PROFILE

from .boot_probe import FIRMWARE, build
from .capture_profile import staged
from .first_start import hold, modes

JAKE_RECORDED_PACKET = '00000000d00701ff008000070000aaf8'
DRAIN_SECONDS = 20
# BACK cancels a page and leaves the packet at ...05...; every page needs MENU/OK.
ACCEPT_KEY, MAX_PAGES = 'EXE_M', 16
# Jake's declared external detector result. Unmeasured and off unless a run selects it.
face_result_profile = None


def options():
    recipe = RECIPES[FIRMWARE]
    # M45: X100T_CLOCK_SECONDS_2000 sets the real-time clock (the power controller's clock input) for runs that need
    # a different boot time; unset, it stays 0 as every earlier run used.
    clock = int(os.environ.get('X100T_CLOCK_SECONDS_2000', '0'), 0)
    selected = dict(option_preset(recipe.option_overlay_id, private=recipe.private_options), clock_seconds_2000=clock)
    selected.pop('secondary_bus_profile', None)
    if face_result_profile is not None:
        selected['face_result_profile'] = face_result_profile
    return selected


def first_boot():
    """Accept first start and return (packet hex, NAND bytes, profile, history)."""
    board, profile = build()
    keys = PhysicalKeyTransport(board, firmware_document(registry.load(FIRMWARE)), instruction_limit=20_000_000_000)
    history = []
    hold(board, 40)
    for _ in range(MAX_PAGES):
        keys.set_key(ACCEPT_KEY, True)
        hold(board, 0.2)
        keys.set_key(ACCEPT_KEY, False)
        hold(board, 2)
        history.append(dict(modes(board), key=ACCEPT_KEY))
        print(history[-1], flush=True)
        if history[-1]['ui'] == 3:
            break
    hold(board, DRAIN_SECONDS)
    if board.nand.state()['busy']:
        raise RuntimeError('Stock NAND work did not drain')
    power = next(device for device in board.devices if type(device).__name__ == 'PowerInputs')
    packet = persistent_packet(power).hex()
    nand = board.nand.medium().to_bytes()
    board.close()
    return packet, nand, profile, history


def second_boot(packet, nand, profile, scene=None, card=False, capture=0):
    body = thaw(profile.board)
    body['inputs']['mcu_packet_hex'] = packet
    extra = dict(sd_card_profile=BLANK_SDHC_PROFILE, sd_card_present=True) if card else {}
    retained = replace(profile, board=freeze(body))
    if capture:
        retained = staged(retained, capture)
        extra['sensor_frame_clock'] = 'periodic'
    board = make_board(firmware_profile=retained, discovery=False, **options(), **extra)
    board.nand.restore(nand)
    if scene is not None:
        board.set_scene_rgb(scene.width, scene.height, scene.convert('RGB').tobytes())
    board.quantum = options().get('quantum', 1000)
    return board


def bars(width=720, height=480):
    """A declared synthetic scene: six saturated bars over a gray ramp."""
    image = Image.new('RGB', (width, height))
    colors = ((200, 40, 40), (40, 180, 60), (40, 60, 200), (210, 190, 40), (40, 190, 200), (190, 50, 190))
    for x in range(width):
        color = colors[x * len(colors) // width]
        for y in range(height):
            image.putpixel((x, y), color if y < height * 2 // 3 else (x * 255 // width,) * 3)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--instructions', type=int, default=400_000_000)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    packet, nand, profile, history = first_boot()
    print('first boot', history[-1], 'packet', packet, 'nand', hashlib.sha256(nand).hexdigest()[:16], flush=True)
    report = dict(packet=packet, matches_recorded=packet == JAKE_RECORDED_PACKET, first_boot=history,
                  nand_sha256=hashlib.sha256(nand).hexdigest(), samples=[], failure=None)
    (args.output / 'nand.bin').write_bytes(nand)
    board = second_boot(packet, nand, profile, bars())
    try:
        while board.instructions < args.instructions:
            board.run(20_000_000)
            report['samples'].append(modes(board))
            print(json.dumps(report['samples'][-1]), flush=True)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {error}'
        print('FAILED', report['failure'][:300], flush=True)
    (args.output / 'two-boot.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
