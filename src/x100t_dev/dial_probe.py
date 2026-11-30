# SPDX-License-Identifier: GPL-2.0-or-later
"""Test a provisional X100T command dial on GPIO 3.8/3.9. Local overlay, emulator only.

The pin pair follows X-E2 and X100T's stock reader rows 0x2b and 0x2c. GPIO 3.9 and the direction are
not located on X100T, so stock's response is the evidence: if the Q film tile does not move, nothing
is claimed. This adds an input device model to the board profile; it changes no stock code or RAM.
"""
import argparse
from dataclasses import replace
import json
from pathlib import Path

from emulator.boards.profile import freeze, thaw

from . import film_assets, power_cycle, rec_film
from .film_processing_mod import BUILD
from .film_capture import patch_means, shoot
from .first_start import hold, modes
from .metadata_audit import maker_note
from .power_cycle import boot_install, film_list, with_charge_bank
from .shutter_probe import saved
from .two_boot import second_boot as real_second_boot

PINS = [dict(port=3, pin=8), dict(port=3, pin=9)]
CONNECTION = 'controls-encoder-3-8-3-9'
ENCODER = dict(name='command_dial', options=dict(pins=PINS, phase_ticks=120000, rest_phase=3), counter=None)


def with_dial(profile):
    body = thaw(profile.board)
    body['encoders'] = list(body.get('encoders') or []) + [ENCODER]
    return replace(profile, board=freeze(body))


def second_boot(packet, nand, profile, scene=None, card=False, capture=0):
    return real_second_boot(packet, nand, with_dial(with_charge_bank(profile)), scene, card, capture)


def control(left_sign):
    wire = lambda sign: [dict(kind='gpio_quadrature', connection_id=CONNECTION, pins=PINS, cycle_sign=sign)]
    return dict(keys=['CMD_LEFT', 'CMD_RIGHT', 'CMD_PUSH'], input=dict(CMD_LEFT=wire(left_sign), CMD_RIGHT=wire(-left_sign)),
                actions=dict(decrease=dict(keys=['CMD_LEFT']), increase=dict(keys=['CMD_RIGHT'])), positions=[])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--script', default='K_Q RIGHT RIGHT RIGHT DOWN')
    parser.add_argument('--detents', default='1 1 1 -1')
    parser.add_argument('--shoot', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source = args.media
    power_cycle.second_boot = second_boot
    rec = power_cycle.start_board((source / 'nand.bin').read_bytes(), (source / 'packet.txt').read_text(), args.output, (source / 'card.bin').read_bytes())
    board = rec.board
    report = dict(failure=None, rows=[])
    try:
        boot_install(rec, json.loads((BUILD / 'manifest.json').read_text()), BUILD, film_list(10), report)
        board.run(150_000_000)
        rec.keys.document['facts']['controls']['value']['controls']['command_dial'] = control(1)
        for index, key in enumerate(args.script.split()):
            rec.tap(key, 0.6)
            rec.capture(f'k{index:02d}-{key}')
        for index, detents in enumerate(int(v) for v in args.detents.split()):
            rec.keys.rotate('command_dial', detents)
            hold(board, 1)
            rec.capture(f'd{index:02d}')
            report['rows'].append(dict(detents=detents, **modes(board)))
            print(report['rows'][-1], flush=True)
        if args.shoot:
            rec.tap('EXE_M', 1)
            rec.tap('K_Q', 1)
            hold(board, 2)
            report['selected'] = modes(board)
            rec.capture('after-q')
            shoot(rec)
            photos = saved(board, args.output)
            path = args.output / Path(photos[-1]['path']).name
            report['photo'] = dict(file=path.name, film_mode=maker_note(path.read_bytes()).get('0x1401'), patches=patch_means(path)[:3])
            print(report['selected'], report['photo'], flush=True)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:400]}'
    (args.output / 'run.json').write_text(json.dumps({k: v for k, v in report.items() if k != 'boot_placed'}, indent=1))
    print(report['failure'])


if __name__ == '__main__':
    main()
