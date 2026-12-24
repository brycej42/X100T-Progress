# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 tools. Importing this package installs the write guard for M83 (src/x100t_dev/write_guard.py): sealed
milestones' evidence is read-only for every M83 tool and its children."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import write_guard  # noqa: E402

MILESTONE = 83
write_guard.install(MILESTONE)
PROV = write_guard.output_dir(MILESTONE)
