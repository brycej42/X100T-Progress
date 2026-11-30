# SPDX-License-Identifier: GPL-2.0-or-later
"""Press the stock two-stage shutter in UI 3 / system 1 and record what happens.

Emulator only. Both contacts are declared GPIO inputs from X100T facts. A refusal
from unmodeled hardware is the expected result and names the next device to model.
"""
import argparse
import json
from pathlib import Path

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles

from .first_start import hold, modes
from .rec_film import Rec

S1, S2, PRESSED, RELEASED = (0, 2), (0, 3), 0, 1


def contact(rec, pin, level):
    device = next(item for item in rec.board.devices if type(item).__name__ == 'BootInputs')
    device.set_gpio_input_pin(*pin, level, source='declared two-stage shutter contact')


def press(rec, half_seconds, settle_seconds):
    board, card = rec.board, CardFiles.for_board(rec.board)
    result = dict(start=modes(board), revision_before=card.state()['revision'], stages=[], failure=None)
    try:
        contact(rec, S1, PRESSED)
        hold(board, half_seconds)
        result['stages'].append(dict(modes(board), stage='half'))
        rec.capture('half-press')
        contact(rec, S2, PRESSED)
        hold(board, 0.3)
        result['stages'].append(dict(modes(board), stage='full'))
        contact(rec, S2, RELEASED)
        contact(rec, S1, RELEASED)
        for second in range(int(settle_seconds)):
            hold(board, 1.0)
            result['stages'].append(dict(modes(board), stage=f'after-{second}'))
        rec.capture('after')
    except Exception as error:
        result['failure'] = f'{type(error).__name__}: {error}'
        result['at'] = modes(board)
        result['board_failure'] = str(getattr(board, 'failure', None))
    state = card.state()
    result.update(revision_after=state['revision'], entries=str(card.tree().get('entries'))[:800])
    return result


def saved(board, output):
    from tools.photo_files import camera_files, photo_bytes
    medium = CardFiles.for_board(board).medium()
    photos = []
    for entry in camera_files(medium):
        data, metadata = photo_bytes(medium, entry['path'])
        name = Path(metadata['path']).name
        (output / name).write_bytes(bytes(data))
        photos.append({key: value for key, value in metadata.items() if isinstance(value, (int, str))})
    return photos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nand', type=Path, required=True)
    parser.add_argument('--card', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=int, default=2)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rec = Rec(args.nand.read_bytes(), args.output, card=True, capture=args.capture)
    CardFiles.for_board(rec.board).retain(CardMedium.restored(args.card.read_bytes()), True, False)
    rec.board.run(150_000_000)
    report = press(rec, 2.5, 25)
    report['photos'] = saved(rec.board, args.output)
    (args.output / 'shutter.json').write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: v for k, v in report.items() if k != 'stages'}, default=str)[:1200])
    print([(s['stage'], s['ui'], s['system']) for s in report['stages']][:8])


if __name__ == '__main__':
    main()
