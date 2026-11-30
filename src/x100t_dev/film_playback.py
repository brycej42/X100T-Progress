# SPDX-License-Identifier: GPL-2.0-or-later
"""Native playback of stock and added-film photos. Emulator only; run with fork_env.sh.

shoot-added   take one photo per added film with native keys, then browse them
shoot-stock   take one photo per stock film with native keys, then browse them
browse        cold start from a saved card, with or without the adapter, and browse

Every screen is recorded. Playback depends on the provisional usbcharge bank.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image
from tools.emulator.prepare.card import CardFiles

from .film_capture import patch_means, shoot
from .film_menu_run import NAMES, choose
from .film_processing_mod import BUILD, Adapter
from .first_start import hold, modes
from .power_cycle import boot_install, film_list, packet_of, start_board
from .rec_sweep import select_next
from .shutter_probe import saved
from . import two_boot

ROOT = Path(__file__).resolve().parents[4]
ORIGINAL = ROOT / '.tools/x100t-dev/reports/persist/media-original'
PAGES = 3


def manifest():
    return json.loads((BUILD / 'manifest.json').read_text())


def film_mode(data):
    """MakerNote tag 0x1401 from raw JPEG bytes."""
    start = data.find(b'FUJIFILM\x0c\x00\x00\x00')
    if start < 0:
        return None
    for index in range(struct.unpack_from('<H', data, start + 12)[0]):
        tag, kind, count, value = struct.unpack_from('<HHII', data, start + 14 + index * 12)
        if tag == 0x1401:
            return dict(kind=kind, count=count, value=hex(value & 0xffff))
    return dict(absent=True)


def screen(rec, name):
    row = rec.capture(name)
    return dict(name=name, ui=row['ui'], system=row['system'], fsim=row['fsim'],
                main=(row.get('main') or {}).get('sha256'), panel=(row.get('panel') or {}).get('sha256'))


def display_patches(path):
    """Mean RGB of the 12 patch centers in a scanout image."""
    pixels = np.asarray(Image.open(path).convert('RGB'), float)
    height, width = pixels.shape[:2]
    rows = []
    for index in range(12):
        x, y = int((index % 4 + 0.5) * width / 4), int((index // 4 + 0.5) * height / 3)
        rows.append(pixels[y - 20:y + 20, x - 20:x + 20].mean((0, 1)).round(2).tolist())
    return rows


def browse(rec, count, output, prefix):
    """Enter playback, read each image and its information pages, return to REC."""
    rows = []
    rec.tap('K_PLAY', 4)
    for index in range(count):
        row = screen(rec, f'{prefix}-{index:02d}-image')
        row['display_patches'] = display_patches(output / f'{prefix}-{index:02d}-image-panel.png')
        row['pages'] = []
        for page in range(PAGES):
            rec.tap('DISP_B', 1.5)
            row['pages'].append(screen(rec, f'{prefix}-{index:02d}-page{page}'))
        rows.append(row)
        print(prefix, index, row['ui'], row['fsim'], flush=True)
        rec.tap('LEFT', 3)
    rec.tap('K_PLAY', 3)
    return rows


def save(rec, output):
    board = rec.board
    (output / 'card.bin').write_bytes(CardFiles.for_board(board).medium().to_bytes())
    (output / 'nand.bin').write_bytes(board.nand.medium().to_bytes())
    (output / 'packet.txt').write_text(packet_of(board))


def photos(rec, output, count):
    rows = []
    for item in saved(rec.board, output):
        path = output / Path(item['path']).name
        data = path.read_bytes()
        rows.append(dict(file=path.name, sha256=item['sha256'], bytes=len(data), film_mode=film_mode(data),
                         size=list(Image.open(path).size), patches=patch_means(path)))
    return rows


def shoot_added(rec, adapter, output):
    fsims = []
    for index in range(6):
        choose(rec, 6 if index == 0 else 1, 'DOWN', output, f'select{index}')
        fsims.append(modes(rec.board)['fsim'])
        shoot(rec)
    return fsims, 6


def shoot_stock(rec, adapter, output):
    fsims = []
    for index in range(11):
        if index:
            select_next(rec)
        fsims.append(modes(rec.board)['fsim'])
        shoot(rec)
    return fsims, 11


def shoot_mono(rec, adapter, output):
    """ACROS, +Ye, +R, +G, then the four stock monochrome controls, on one scene."""
    fsims = []
    for index in range(8):
        choose(rec, 11 if index == 0 else 1, 'DOWN', output, f'mono-{index}')
        fsims.append(modes(rec.board)['fsim'])
        shoot(rec)
    return fsims, 8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('shoot-added', 'shoot-stock', 'shoot-mono', 'browse'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--media', type=Path, default=ORIGINAL)
    parser.add_argument('--card', type=Path)
    parser.add_argument('--adapter', choices=('boot', 'none'), default='boot')
    parser.add_argument('--count', type=int, default=6)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    card = (args.card or args.media / 'card.bin').read_bytes()
    rec = start_board((args.media / 'nand.bin').read_bytes(), (args.media / 'packet.txt').read_text(), args.output, card)
    board = rec.board
    report = dict(mode=args.mode, adapter=args.adapter, failure=None)
    adapter = None
    try:
        if args.adapter == 'boot':
            adapter = boot_install(rec, manifest(), BUILD, film_list(10), report)
        board.run(150_000_000)
        report['before'] = modes(board)
        if args.mode == 'browse':
            count = args.count
        else:
            shooter = dict(zip(('shoot-added', 'shoot-stock', 'shoot-mono'), (shoot_added, shoot_stock, shoot_mono)))[args.mode]
            report['fsims'], count = shooter(rec, adapter, args.output)
            report['photos'] = photos(rec, args.output, count)
            save(rec, args.output)
        report['before_playback'] = modes(board)
        report['screens'] = browse(rec, count, args.output, 'play')
        report['after_playback'] = modes(board)
        if adapter:
            report['adapter'] = adapter.read()
    except Exception as error:
        from .playback_probe import refusal
        report['failure'] = refusal(board, error)
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k in ('failure', 'fsims', 'before_playback', 'after_playback')})[:900])


if __name__ == '__main__':
    main()
