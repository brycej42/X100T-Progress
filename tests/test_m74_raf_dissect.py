# SPDX-License-Identifier: GPL-2.0-or-later
"""raf_dissect on synthetic RAF containers: region layout, payload dimensions with trailing samples, and CFA difference
location (X100T_M74_RAW_INTEGRITY.md). No camera RAF is read or written."""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports" / "m74_tools"))
import raf_dissect  # noqa: E402

H, W, TRAIL = 12, 18, 4


def raf(path, samples):
    jpeg = b'\xff\xd8\xff\xe0\x00\x04ab\xff\xda\x00\x02' + b'entropy' + b'\xff\xd9'
    tags = struct.pack('>HH', 0x100, 4) + struct.pack('>HH', H, W)
    cfa_header = struct.pack('>I', 1) + tags
    payload = samples.astype('<u2').tobytes()
    jo = 108
    ho = jo + len(jpeg)
    co = ho + len(cfa_header)
    head = b'FUJIFILMCCD-RAW ' + b'0201' + b'\0' * 8 + b'X100T'.ljust(32, b'\0') + b'0100' + b'\0' * 20
    head += struct.pack('>6I', jo, len(jpeg), ho, len(cfa_header), co, len(payload))
    assert len(head) == 108
    Path(path).write_bytes(head + jpeg + cfa_header + payload)


def test_identical_and_located_difference(tmp_path):
    base = np.arange(H * W + TRAIL, dtype=np.int32) % 4000
    other = base.copy()
    other[2 * W + 5] += 3            # row 2, column 5
    other[7 * W + 11] -= 2           # row 7, column 11
    other[H * W + 1] += 1            # one trailing sample
    raf(tmp_path / 'a.RAF', base)
    raf(tmp_path / 'b.RAF', base)
    raf(tmp_path / 'c.RAF', other)
    same = raf_dissect.compare(tmp_path / 'a.RAF', tmp_path / 'b.RAF')
    assert same['file_equal'] and same['cfa_samples']['differing'] == 0
    _, parsed = raf_dissect.parse(tmp_path / 'a.RAF')
    assert parsed['raw_dims'] == (H, W)
    assert parsed['payload_check'] == dict(samples=H * W + TRAIL, h_x_w=H * W, equal=False, trailing_samples=TRAIL)
    diff = raf_dissect.compare(tmp_path / 'a.RAF', tmp_path / 'c.RAF')['cfa_samples']
    assert diff['differing'] == 3 and diff['differing_in_image'] == 2 and diff['trailing_differing'] == 1
    assert diff['row_range'] == (2, 7) and diff['col_range'] == (5, 11) and diff['max_abs'] == 3
    phases = diff['phase_6x6']
    assert phases[(2 % 6) * 6 + 5 % 6] == 1 and phases[(7 % 6) * 6 + 11 % 6] == 1 and sum(phases) == 2
