# SPDX-License-Identifier: GPL-2.0-or-later
"""Drive X100T first start with native ADC keys and log stock modes. Strict, no patches."""
import argparse
import json
from pathlib import Path

from tools import firmware_registry as registry
from tools.bringup.physical_keys import PhysicalKeyTransport
from tools.bringup.reference_inputs import firmware_document

from .boot_probe import FIRMWARE, FSIM, build

UI_MODE, SYSTEM_MODE = 0xcb7df4, 0xca3fc4
TICKS_PER_SECOND = 12_000_000


def modes(board):
    read = lambda address: board.inspect_memory(address, 1)[0]
    return dict(instructions=board.instructions, ticks=board.virtual_ticks, ui=read(UI_MODE), system=read(SYSTEM_MODE),
                fsim=int.from_bytes(board.inspect_memory(FSIM, 4), 'little'))


def hold(board, seconds):
    deadline = board.virtual_ticks + int(seconds * TICKS_PER_SECOND)
    while board.virtual_ticks < deadline:
        board.run(2_000_000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keys', default='DISP_B,EXE_M,EXE_M')
    parser.add_argument('--start-seconds', type=float, default=40)
    parser.add_argument('--settle', type=float, default=2.0)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    board, profile = build()
    document = firmware_document(registry.load(FIRMWARE))
    keys = PhysicalKeyTransport(board, document, instruction_limit=3_000_000_000)
    print('available', sorted(keys.bindings) if hasattr(keys, 'bindings') else 'n/a', flush=True)
    log = dict(profile_sha256=profile.profile_sha256, keys=args.keys.split(','), steps=[], failure=None)
    try:
        hold(board, args.start_seconds)
        log['steps'].append(dict(modes(board), key=None))
        for key in log['keys']:
            keys.set_key(key, True)
            hold(board, 0.2)
            keys.set_key(key, False)
            hold(board, args.settle)
            log['steps'].append(dict(modes(board), key=key))
            print(json.dumps(log['steps'][-1]), flush=True)
    except Exception as error:
        log['failure'] = f'{type(error).__name__}: {error}'
        print('FAILED', log['failure'][:300], flush=True)
    (args.output / 'first-start.json').write_text(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
