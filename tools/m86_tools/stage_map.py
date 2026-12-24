# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 8: the capture-stage words that differ between dumps of one run (b27_stage.py dump-*).
    python reports/m86_tools/stage_map.py RUN [LOW HIGH]      words that differ between stage-0 and later stages"""
import struct
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parents[1] / 'custom-run'


def words(path):
    data = path.read_bytes()
    return struct.unpack(f'<{len(data) // 4}I', data[:len(data) // 4 * 4])


def table(run, low=0, high=0x4000):
    files = sorted((RUNS / run).glob('stage-*.bin'), key=lambda p: int(p.stem.split('-')[1]))
    stages = [words(p) for p in files]
    return len(stages), {4 * i: [s[i] for s in stages] for i in range(min(map(len, stages)))
                         if low <= 4 * i < high and len({s[i] for s in stages}) > 1}


if __name__ == '__main__':
    low, high = (int(v, 0) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 0x4000)
    count, rows = table(sys.argv[1], low, high)
    print(count, 'stages')
    for at, values in rows.items():
        print(hex(at), [hex(v) for v in values])
