# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 Gate 6: label the exact reason the emulator refuses movie recording. Stock only. A read-only MMIO watch records
every write to the warp block (0xFFF65000, 0x14C bytes; FujiMod catalog `warp`) from DRIVE -> movie through S2. The
register file is rebuilt from the last write to each offset before the refusal, and each of the conditions in FujiMod's
warp.rs start() (pinned fork 8ecd0309, GPL-2.0, read only) is evaluated on it here, in Python, as data. The emulator is
not changed and the refusal is never overridden. Emulator only. No camera."""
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

WARP, SIZE = 0xFFF65000, 0x14C


def conditions(r):
    """The checks of warp.rs start() in order, each (name, failed). r: {offset: value}."""
    g = lambda o: r.get(o, 0)
    src_w, src_h, src_pitch = g(0x18) & 0xFFFF, g(0x18) >> 16, g(0x14) * 2
    dst_w, dst_h, dst_pitch = g(0x28) & 0xFFFF, g(0x28) >> 16, g(0x20) * 2
    w, h = (g(0x54) & 0xFFFF) + 1, (g(0x54) >> 16) + 1
    mode = g(0x34)
    pre = [('DMA/stream enables (0x148 == 0x21, r[1] in {0, 0x40})', not (g(0x148) == 0x21 and g(0x4) in (0, 0x40))),
           ('row pitch <= 32768', g(0x14) > 32768 or g(0x20) > 32768)]
    law = [('mode <= 2', mode > 2),
           ('0x24, 0x30, 0x48 are zero', any(g(o) != 0 for o in (0x24, 0x30, 0x48))),
           ('0x40 == 4096', g(0x40) != 4096), ('0x44 == 4096', g(0x44) != 4096), ('0x4c == 0x10001', g(0x4C) != 0x10001),
           ('source width even', src_w % 2 != 0), ('destination width even', dst_w % 2 != 0), ('output width even', w % 2 != 0),
           ('output width <= destination width', w > dst_w), ('output height <= destination height', h > dst_h),
           ('destination pitch >= 2 x width', dst_pitch < dst_w * 2), ('source pitch multiple of 4', src_pitch % 4 != 0),
           ('destination height <= 8192', dst_h > 8192), ('destination pitch <= 65536', dst_pitch > 65536)]
    geometry = dict(source=dict(width=src_w, height=src_h, pitch=src_pitch), destination=dict(width=dst_w, height=dst_h, pitch=dst_pitch),
                    output=dict(width=w, height=h), mode=mode)
    return pre, law, geometry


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
    report = dict(window=[hex(WARP), hex(WARP + SIZE)], failure=None)
    board.begin_mmio_watch((MmioWindow(WARP, WARP + SIZE - 1),), limit=2_000_000)
    try:
        for key in ['DRIVE'] + ['DOWN'] * 8 + ['EXE_M']:
            rec.tap(key, 0.8)
        report['movie_modes'] = modes(board)
        rec.tap('S2', 1)
        hold(board, 4)
    except Exception as error:
        report['failure'] = f'{type(error).__name__}: {str(error)[:300]}'
    rows = board.end_mmio_watch()
    writes = [(row.address - WARP, row.value, row.pc) for row in rows if row.operation.value == 'write']
    regs, writers = {}, {}
    for off, value, pc in writes:
        regs[off], writers[off] = value, pc
    pre, law, geometry = conditions(regs)
    report.update(writes=len(writes), registers={hex(o): hex(v) for o, v in sorted(regs.items())},
                  writers={hex(o): hex(p) for o, p in sorted(writers.items())}, geometry=geometry,
                  preconditions=[dict(check=n, failed=f) for n, f in pre], law=[dict(check=n, failed=f) for n, f in law],
                  failed_law=[n for n, f in law if f])
    (args.output / 'warp.json').write_text(json.dumps(report, indent=1))
    print(report['failure'], report['writes'], report['failed_law'], json.dumps(geometry))


if __name__ == '__main__':
    main()
