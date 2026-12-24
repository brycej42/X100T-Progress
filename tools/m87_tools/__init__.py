# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 tools. Importing this package installs the write guard for M87 (src/x100t_dev/write_guard.py): every sealed
milestone's evidence, M85's included, is read-only for every M87 tool and its children. M87 output goes to
reports/m87-prov (PROV), reports/custom-run/m87-*, m59-experimental/m60/.../m87-* and m59-experimental/m87.

M87 correction (X100T_M87_TEST_INVENTORY.md): M85's tests imported the m85_tools package, whose guard 85 refuses to
install under a later milestone's guard, so they could not be collected in a later regression. This package accepts a
later guard instead: under it M87's evidence is already read-only, so nothing is installed and PROV is only a path
(writing there is refused by the later guard). An earlier guard still refuses."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import write_guard  # noqa: E402

MILESTONE = 87
_active = write_guard.installed()
if _active is not None and _active > MILESTONE:
    PROV = DEV / 'reports' / f'm{MILESTONE}-prov'
else:
    write_guard.install(MILESTONE)
    PROV = write_guard.output_dir(MILESTONE)
SCRATCH = write_guard.EXPERIMENTAL / f'm{MILESTONE}'
