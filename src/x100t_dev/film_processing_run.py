# SPDX-License-Identifier: GPL-2.0-or-later
"""Run the film processing adapter on a strict REC board.

Emulator only. Film selection is test code: the board selects Velvia through the
native menu, and the adapter processes that native value as the named recipe. Stock
code, the native picker and the native film value are otherwise untouched.

Scenarios
  stock     no adapter
  identity  adapter installed, nothing selected: must match stock
  control   adapter maps Velvia to PROVIA: must match PROVIA
  eterna    adapter maps Velvia to ETERNA (or --film N)
  regression  adapter installed, nothing selected, all 11 stock films photographed
"""
import argparse
import hashlib
import json
from pathlib import Path

from emulator import film_stage
from fujimod._native.emulator import CardMedium
from tools.emulator.prepare.card import CardFiles

from .boot_probe import SHADOW, SHADOW_BYTES
from .film_capture import patch_means, patch_scene, shoot
from .film_processing_mod import BUILD, REGION, Adapter
from .first_start import modes
from tools.emulator.prepare.exr2 import MmioWindow
from .rec_film import BANK, Rec
from .rec_sweep import select_next, uploaded
from .shutter_probe import saved

VELVIA = 3
STILL_BANK = (0xfff44000, 0xfff46000)
ROOT = Path(__file__).resolve().parents[4]
NAND = ROOT / '.tools/x100t-dev/reports/two-boot-2/nand.bin'
CARD = ROOT / '.tools/x100t-dev/reports/card-1/card.bin'


def shadow_words(board):
    shadow = bytes(board.inspect_memory(SHADOW, SHADOW_BYTES))
    return shadow, {hex(k): hex(v) for k, v in sorted(film_stage.registers_from_shadow(shadow).items())}


def photograph(rec, output, known):
    shoot(rec)
    fresh = [item for item in saved(rec.board, output) if item['path'] not in known]
    known.update(item['path'] for item in fresh)
    name = Path(fresh[-1]['path']).name
    return dict(file=name, sha256=fresh[-1]['sha256'], bytes=fresh[-1]['bytes'], patches=patch_means(output / name))


def regression(rec, manifest, output):
    adapter = Adapter(rec.board, manifest)
    adapter.install()
    rows, known = [], set()
    for index in range(11):
        writes = select_next(rec) if index else []
        state = modes(rec.board)
        _, words = shadow_words(rec.board)
        row = dict(fsim=state['fsim'], ui=state['ui'], system=state['system'], words=words, uploaded=uploaded(writes),
                   **photograph(rec, output, known))
        rows.append(row)
        (output / 'regression.json').write_text(json.dumps(dict(rows=rows, adapter=adapter.read()), indent=1))
        print(index, row['fsim'], row['sha256'][:12], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', choices=('stock', 'identity', 'control', 'eterna', 'regression'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--film', type=int, default=14)
    parser.add_argument('--scale', type=float, default=1.0)
    parser.add_argument('--no-photo', action='store_true')
    parser.add_argument('--trace', action='store_true', help='investigation build with call trace and still bank watch')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    directory = BUILD.with_name('build-trace') if args.trace else BUILD
    manifest = json.loads((directory / 'manifest.json').read_text())
    rec = Rec(NAND.read_bytes(), args.output, card=True, capture=2, scene=patch_scene(scale=args.scale))
    board = rec.board
    CardFiles.for_board(board).retain(CardMedium.restored(CARD.read_bytes()), True, False)
    board.run(150_000_000)
    if args.scenario == 'regression':
        regression(rec, manifest, args.output)
        return
    report = dict(scenario=args.scenario, film=args.film, region_sha256=manifest['region_sha256'], failure=None)
    adapter = None
    known = set()
    try:
        report['before'] = modes(board)
        raw, report['provia_words'] = shadow_words(board)
        (args.output / 'shadow-provia.bin').write_bytes(raw)
        if not args.no_photo:
            report['provia_photo'] = photograph(rec, args.output, known)
        if args.scenario != 'stock':
            adapter = Adapter(board, manifest, directory)
            report['installed'] = adapter.install()
            if args.scenario == 'control':
                adapter.select(VELVIA, 0)
            elif args.scenario == 'eterna':
                adapter.select(VELVIA, args.film)
        writes = select_next(rec)
        report['after'] = modes(board)
        report['uploaded'] = uploaded(writes)
        report['upload_pcs'] = sorted({hex(item.pc) for item in writes})
        raw, report['selected_words'] = shadow_words(board)
        (args.output / 'shadow-selected.bin').write_bytes(raw)
        if adapter:
            report['after_select'] = adapter.read()
        if not args.no_photo:
            if args.trace:
                board.begin_mmio_watch((MmioWindow(*STILL_BANK), MmioWindow(*BANK)), limit=2_000_000)
            report['selected_photo'] = photograph(rec, args.output, known)
            if args.trace:
                rows = [row for row in board.end_mmio_watch() if row.operation.value == 'write']
                report['still_writes'] = [dict(address=hex(r.address), value=hex(r.value), pc=hex(r.pc)) for r in rows
                                          if STILL_BANK[0] <= r.address < STILL_BANK[1]]
                report['bank_writes'] = [dict(address=hex(r.address), value=hex(r.value), pc=hex(r.pc)) for r in rows
                                         if BANK[0] <= r.address < BANK[1]]
        if adapter:
            report['after_photo'] = adapter.read()
            if args.trace:
                (args.output / 'trace.json').write_text(json.dumps(adapter.trace(), indent=0))
            built = (directory / 'emulated-ram-region.bin').read_bytes()
            report['region_code_intact'] = bytes(board.inspect_memory(REGION + 0x100, len(built) - 0x100)) == built[0x100:]
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {error}'
    (args.output / 'run.json').write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ('provia_words', 'selected_words', 'uploaded')}, indent=0)[:2500])


if __name__ == '__main__':
    main()
