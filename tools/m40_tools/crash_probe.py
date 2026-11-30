# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 Gate 2: still_effects, unchanged, with one read-only addition at the start of its power-off loop: the bytes of the
research candidate [0x4D0000, 0x600000) (the mod's code and state at 0x5A0000-0x600000, its menu tables and card-plan
rows below that) are written to OUTPUT/poweroff-candidate.bin, and the mod's state words, store words and the seven
slot-hook words to OUTPUT/poweroff-state.json. The original power-off loop then runs unmodified. Nothing feeds back
into emulation. Launch through x100t_dev.launch (it verifies the fork). Emulator only; no camera.

Usage: python -m x100t_dev.launch -- -X faulthandler reports/m40_tools/crash_probe.py <still_effects arguments>"""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src'))
from x100t_dev import still_effects as SE  # noqa: E402

CANDIDATE = (0x4D0000, 0x600000)


def main():
    output = Path(sys.argv[sys.argv.index('--output') + 1])
    original = SE.run_to_halt

    def run_to_halt(rec, *args, **kwargs):
        board = rec.board
        (output / 'poweroff-candidate.bin').write_bytes(bytes(board.inspect_memory(CANDIDATE[0], CANDIDATE[1] - CANDIDATE[0])))
        state = dict(instructions=board.instructions, ticks=board.virtual_ticks,
                     state_words=list(struct.unpack('<64I', bytes(board.inspect_memory(SE.STATE, 256)))),
                     store_words=list(struct.unpack('<16I', bytes(board.inspect_memory(SE.STATE + 0x540, 64)))),
                     slot_site_words={hex(s): hex(SE.u32(board, s)) for s in SE.SLOT_ICON_SITES},
                     pcs=[hex(r[0]) for r in board.execution_boundary()[3]])
        (output / 'poweroff-state.json').write_text(json.dumps(state, indent=1))
        return original(rec, *args, **kwargs)

    SE.run_to_halt = run_to_halt
    SE.main()


if __name__ == '__main__':
    main()
