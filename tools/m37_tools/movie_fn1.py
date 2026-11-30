# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 Gate 4: the second movie refusal, independently and stock only (no mod, no menu). Boot, then press Fn1
(KEY_FUNCTION3), whose stock default is MOVIE. Read-only MMIO watches record, in order, every write to the warp block
(0xFFF65000, 0x14C bytes) and the image scaler (0xFFF47000, 0x84 bytes; catalog `image-scaler`). On a refusal the
scaler register file is rebuilt from the last writes, its source raster decoded with the pinned model's own field rules
(scaler.rs start(): address 0x10, size 0x18, pitch 0x14; START at 0x04, mode = written value), and the source bytes are
read by inspection to count packed-422 pairs whose Cb or Cr byte is zero (the model's has_zero_chroma test). The
emulator is not changed and no refusal is overridden. Emulator only. No camera."""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
sys.path.insert(0, str(HERE.parent))
from tools.emulator.prepare.exr2 import MmioWindow
from x100t_dev import two_boot
from x100t_dev.film_processing_run import CARD, NAND
from x100t_dev.first_start import hold, modes
from x100t_dev.power_cycle import start_board
from m34_tools.movie_warp import conditions as warp_conditions

WARP, WARP_SIZE = 0xFFF65000, 0x14C
SCALER, SCALER_SIZE = 0xFFF47000, 0x84


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    two_boot.face_result_profile = 'empty'
    os.environ.setdefault('X100T_FACE_RESULT_TICKS', '2400000')
    rec = start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, args.output, CARD.read_bytes())
    board = rec.board
    board.run(150_000_000)
    report = dict(failure=None, route='boot -> KEY_FUNCTION3 (Fn1, stock default MOVIE)')
    board.begin_mmio_watch((MmioWindow(WARP, WARP + WARP_SIZE - 1), MmioWindow(SCALER, SCALER + SCALER_SIZE - 1)), limit=4_000_000)
    try:
        rec.tap('KEY_FUNCTION3', 1)
        report['after_press_modes'] = modes(board)
        hold(board, 6)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    rows = [row for row in board.end_mmio_watch() if row.operation.value == 'write']
    order, warp, scaler, starts = [], {}, {}, []
    for k, row in enumerate(rows):
        block = 'warp' if WARP <= row.address < WARP + WARP_SIZE else 'scaler'
        off = row.address - (WARP if block == 'warp' else SCALER)
        (warp if block == 'warp' else scaler)[off] = row.value
        if block == 'scaler' and off == 4 and row.value & 1:
            starts.append(dict(index=k, value=row.value, pc=hex(row.pc)))
        if not order or order[-1]['block'] != block:
            order.append(dict(block=block, first_index=k, first_pc=hex(row.pc)))
    report.update(writes=len(rows), block_order=order[:40], scaler_starts=starts[-10:],
                  scaler_registers={hex(o): hex(v) for o, v in sorted(scaler.items())},
                  warp_registers={hex(o): hex(v) for o, v in sorted(warp.items())})
    if warp:
        report['warp_failed_law'] = [n for n, f in warp_conditions(warp)[1] if f]
    if scaler:
        g = lambda o: scaler.get(o, 0)
        src = dict(address=g(0x10) & 0x3FFFFFFF, width=g(0x18) & 8191, height=g(0x18) >> 16 & 8191, pitch=(g(0x14) & 32767) * 2)
        report['scaler_source'] = {k: hex(v) if k == 'address' else v for k, v in src.items()}
        if src['width'] and src['height'] and src['pitch']:
            zero_pairs, rows_with_zero, pairs = 0, 0, 0
            for y in range(src['height']):
                line = bytes(board.inspect_memory(src['address'] + y * src['pitch'], src['width'] * 2))
                z = sum(1 for x in range(0, len(line) - 3, 4) if line[x + 2] == 0 or line[x + 3] == 0)
                pairs += len(line) // 4
                zero_pairs += z
                rows_with_zero += z > 0
            report['scaler_source_zero_chroma'] = dict(pairs=pairs, zero_pairs=zero_pairs, rows_with_zero=rows_with_zero,
                                                       note='read after the refusal; the buffer may since have changed')
    (args.output / 'fn1_movie.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], len(rows), [o['block'] for o in order][:12], report.get('warp_failed_law'), report.get('scaler_starts', [])[-1:],
          report.get('scaler_source'), report.get('scaler_source_zero_chroma'))


if __name__ == '__main__':
    main()
