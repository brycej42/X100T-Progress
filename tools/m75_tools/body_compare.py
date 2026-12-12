# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: masked whole-body comparison of X100T routines against their X70 counterparts (same mask as
reports/m71_tools/match.py; exact words also counted). Read only.
    python reports/m75_tools/body_compare.py OUT.json"""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m71_tools import match as m71  # noqa: E402
from m75_tools.match_geometry import word_at  # noqa: E402

# (name, X100T start, X70 start, words): bodies as far as the next routine of the X70 symbol table
PAIRS = [
    ('record_prepare_capture_compression', 0x11693bc, 0x116d194, (0x116d7ec - 0x116d194) // 4),
    ('record_prepare_direct_capture_compression', 0x1169a14, 0x116d7ec, 0x150),
    ('image_setup_descriptors', 0x1cadd50, 0x1ccdd50, 0x100),
    ('stream_initialize_image', 0x1caf310, 0x1ccf310, 0x80),
    ('record_prepare_capture_output', 0x1167f24, 0x116bcfc, 0x80),
    ('capture_build_metadata_blocks', 0x11c5430, 0x11c95c0, 0x180),
    ('image_warp_build_parameters', 0x97ea1c, 0x97b170, 0x80),
    ('metadata_get_quality', 0x1cb6c38, 0x1cd6c38, 0x40),
    ('metadata_find_quality_profile_index', 0x1cb66fc, 0x1cd66fc, 0x60),
]


def main(out):
    _, xt = m71.x100t_words()
    x70, _ = m71.x70_image()
    rows = []
    for name, a, b, n in PAIRS:
        wa = [word_at(xt, a + 4 * k) for k in range(n)]
        wb = [word_at(x70, b + 4 * k) for k in range(n)]
        exact = sum(x == y for x, y in zip(wa, wb))
        masked = sum(m71.mask(x) == m71.mask(y) for x, y in zip(wa, wb))
        first_diff = next((k for k in range(n) if m71.mask(wa[k]) != m71.mask(wb[k])), None)
        row = dict(name=name, x100t=hex(a), x70=hex(b), words=n, exact=exact, masked=masked,
                   first_masked_difference=None if first_diff is None else hex(a + 4 * first_diff))
        rows.append(row)
        print(row)
    Path(out).write_text(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
