# SPDX-License-Identifier: GPL-2.0-or-later
"""M62: where the X100T's key calibration bytes physically live (approved emulator, stock + build7 media path as M61).
Reads the configuration pointer, the virtual words the approved key driver reads (read_memory) and the physical
words at the same numbers (inspect_memory), at REC and after 150 M instructions; prints any address translation the
board exposes. Read-only probe: no writes, no stubs. Usage: python reports/m62_tools/cfg_mapping.py OUT_DIR"""
import json
import sys
from pathlib import Path

sys.path.insert(0, 'src')
from x100t_dev import power_cycle, two_boot  # noqa: E402
from x100t_dev.film_processing_run import CARD, NAND  # noqa: E402

OFFSETS = (14302, 14304, 14310, 14312, 14314, 14316, 14318, 14320, 14322, 14324, 14326, 14328)


def snapshot(board, label):
    row = dict(label=label, instructions=board.instructions,
               pointer=bytes(board.read_memory(0xbe0548, 4)).hex())
    row['virtual'] = {o: int.from_bytes(bytes(board.read_memory(o, 2)), 'little') for o in OFFSETS}
    row['physical'] = {o: int.from_bytes(bytes(board.inspect_memory(o, 2)), 'little') for o in OFFSETS}
    row['virtual_0'] = bytes(board.read_memory(0, 32)).hex()
    row['physical_0'] = bytes(board.inspect_memory(0, 32)).hex()
    for name in ('translate', 'virtual_to_physical', 'translate_address', 'mmu_translate'):
        fn = getattr(board, name, None)
        if fn:
            try:
                row['translation'] = {o: fn(o) for o in (0, 0x37e6)}
                row['translation_api'] = name
            except Exception as e:  # recorded, not hidden
                row.setdefault('translation_errors', []).append(f'{name}: {type(e).__name__}: {e}')
    print(json.dumps(row), flush=True)
    return row


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True)
    rec = power_cycle.start_board(NAND.read_bytes(), two_boot.JAKE_RECORDED_PACKET, out, CARD.read_bytes(), scale=1.0)
    b = rec.board
    rows = [snapshot(b, 'rec')]
    b.run(150_000_000)
    rows.append(snapshot(b, 'rec+150M'))
    api = sorted(n for n in dir(b) if any(k in n.lower() for k in ('transl', 'mmu', 'phys', 'inspect', 'memory')))
    (out / 'mapping.json').write_text(json.dumps(dict(rows=rows, board_api=api), indent=1))


if __name__ == '__main__':
    main()
