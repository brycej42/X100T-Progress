# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track E (X100T_M83_STACK_MARGIN.md): M82's static stack bound (reports/m82_tools/stack_static.py, unchanged) over
the M83 sources, under the write guard, into M83's provenance. Read only: nothing is written into the camera image.

    python reports/m83_tools/stack_static.py NAME        # NAME.json; X100T_THUMB in the environment selects Thumb"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import PROV  # noqa: E402  (installs the guard)
from m82_tools.stack_static import main  # noqa: E402

if __name__ == '__main__':
    (PROV / 'stack').mkdir(parents=True, exist_ok=True)
    main(str(PROV / 'stack' / (sys.argv[1] + '.json')))
