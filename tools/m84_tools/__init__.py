# SPDX-License-Identifier: GPL-2.0-or-later
"""M84 tools. Importing this package installs the write guard for M84 (src/x100t_dev/write_guard.py): every sealed
milestone's evidence, M83's included, is read-only for every M84 tool and its children. M84 output goes to
reports/m84-prov (PROV), reports/custom-run/m84-*, m59-experimental/m60/.../m84-* and m59-experimental/m84."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import write_guard  # noqa: E402

MILESTONE = 84
write_guard.install(MILESTONE)
PROV = write_guard.output_dir(MILESTONE)
SCRATCH = write_guard.EXPERIMENTAL / f'm{MILESTONE}'
