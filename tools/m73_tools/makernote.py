# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: the M72 maker-note reader plus 0x1403 (development dynamic range, the DR percentage) and 0x1404 / 0x100f if
present. Read only.

    python reports/m73_tools/makernote.py JPEG [JPEG ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m72_tools import makernote as m72  # noqa: E402

m72.TAGS.update({0x1403: 'development_dynamic_range'})

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, m72.read(p))
