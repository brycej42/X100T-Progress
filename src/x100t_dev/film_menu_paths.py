# SPDX-License-Identifier: GPL-2.0-or-later
"""Persistence and menu path probes for native added films. Emulator only.

persist   select a film, restart retaining NAND, with or without the adapter after boot
keys      press a key script, capturing the panel after each key
"""
import argparse
import json
import struct
from pathlib import Path

from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles

from .film_capture import patch_means, patch_scene, shoot
from .film_menu import FilmMenu
from . import film_assets
from .film_menu_run import NAMES, choose
from .film_processing_mod import BUILD, Adapter
from .film_processing_run import CARD, NAND, photograph, shadow_words
from .first_start import hold, modes
from .rec_film import Rec
from .shutter_probe import saved

BRACKET_SLOTS = 0xca2704 + 0x684


def start(nand, output, scale=0.3, install=True):
    rec = Rec(nand, output, card=True, capture=2, scene=patch_scene(scale=scale))
    CardFiles.for_board(rec.board).retain(CardMedium.restored(CARD.read_bytes()), True, False)
    rec.board.run(150_000_000)
    adapter = None
    if install:
        manifest = json.loads((BUILD / 'manifest.json').read_text())
        adapter = Adapter(rec.board, manifest)
        adapter.install()
        FilmMenu(rec.board, [(14 + i, NAME) for i, NAME in enumerate(NAMES)], film_assets.load()).plan().install()
    return rec, adapter


def persist(output, stock=False):
    report = dict(failure=None, stock_control=stock)
    rec, adapter = start(NAND.read_bytes(), output / 'first', install=not stock)
    choose(rec, 1 if stock else 6, 'DOWN', output / 'first', 'select')
    hold(rec.board, 8)
    report['selected'] = modes(rec.board)
    if rec.board.nand.state()['busy']:
        raise RuntimeError('NAND busy')
    saved = rec.board.nand.medium().to_bytes()
    original = NAND.read_bytes()
    report['nand_changed'] = saved != original
    report['nand_diff_bytes'] = sum(a != b for a, b in zip(saved[:1 << 26], original[:1 << 26]))
    (output / 'nand-after.bin').write_bytes(saved)
    rec.board.close()
    for name, install in (('stock-restart', False),) if stock else (('stock-restart', False), ('adapter-restart', True)):
        target = output / name
        target.mkdir()
        row = dict(failure=None)
        try:
            rec, adapter = start(saved, target, install=install)
            row['after_boot'] = modes(rec.board)
            _, row['words'] = shadow_words(rec.board)
            row['photo'] = photograph(rec, target, set())
            rec.capture('rec')
            row['after_photo'] = modes(rec.board)
            if adapter:
                row['adapter'] = adapter.read()
        except Exception as error:
            row['failure'] = f'{type(error).__name__}: {error}'
            row['board_failure'] = str(getattr(rec.board, 'failure', None))[:500]
        report[name] = row
        (output / 'persist.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if a != 'words'})
                      for k, v in report.items()}, indent=0)[:2500])


def keys(output, script, install=True, media=None):
    """Key script. OPEN opens the menu, SHOOT photographs, others are physical keys."""
    rec, adapter = start((media / 'nand.bin').read_bytes() if media else NAND.read_bytes(), output, install=install)
    rows, known = [], set()
    for index, key in enumerate(script.split()):
        if key == 'OPEN':
            rec.open_menu()
        elif key == 'SHOOT':
            shoot(rec)
        elif key.startswith('ROT:'):
            _, name, detents = key.split(':')
            try:
                rec.keys.rotate(name, int(detents))
            except Exception as error:
                print('ROTATE', type(error).__name__, str(error)[:300], flush=True)
                raise
            hold(rec.board, 0.8)
        else:
            rec.tap(key, 0.6)
        state = {k: v for k, v in rec.capture(f'k{index:02d}-{key.replace(":", "_")}').items() if k in ('ui', 'system', 'fsim')}
        slots = struct.unpack('<3I', bytes(rec.board.inspect_memory(BRACKET_SLOTS, 12)))
        rows.append(dict(index=index, key=key, brackets=list(slots), **state))
    photos = saved(rec.board, output)
    report = dict(rows=rows, adapter=adapter.read() if adapter else None, photos=[dict(file=Path(p['path']).name, sha256=p['sha256'],
                  patches=patch_means(output / Path(p['path']).name)) for p in photos])
    _, report['words'] = shadow_words(rec.board)
    (output / 'keys.json').write_text(json.dumps(report, indent=1))
    print(rows[-1], len(photos))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('persist', 'keys'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--script', default='')
    parser.add_argument('--stock', action='store_true', help='control: Velvia, no adapter')
    parser.add_argument('--media', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if args.mode == 'persist':
        (args.output / 'first').mkdir()
        persist(args.output, args.stock)
    else:
        keys(args.output, args.script, not args.stock, args.media)


if __name__ == '__main__':
    main()
