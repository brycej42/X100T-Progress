# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: experimental-emulator run definitions (X100T_M71_REGISTER_WRITERS.md and the other M71 reports).

    python reports/m71_tools/runs.py setup QUAL_DIR GROUP

Reuses M70's scenes, menu helpers and runner wrapper (reports/m70_tools/runs.py). New: BW/BWE, the runner's bus
transaction watch (experimental/m63_loader/run.py, M71), over the EXR II still engine (FFF44000-FFF46100) and the
live-view processing bank (FFF19000-FFF1A000), around a setting change and around a shot."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m70_tools import runs as m70  # noqa: E402
from m70_tools.runs import M500, tab2, shot  # noqa: E402

STILL, LIVE = (0xFFF44000, 0xFFF46100), (0xFFF19000, 0xFFF1A000)
BW = f'BW:{STILL[0]:#x}:{STILL[1]:#x}:{LIVE[0]:#x}:{LIVE[1]:#x}:{1 << 21}'


def around_change(row, n):
    """Bus watch from before opening the row until after the menu closes (no shot)."""
    return ['R:100', BW] + tab2(row, n) + ['R:50', 'BWE'] + m70.FIELDS


def around_shot(settings):
    """Setting applied first, then a bus watch around the shot only."""
    _, scene, steps = shot('m70-tone', settings, exposure=M500)
    i = steps.index('SHOT')
    return steps[:i] + [BW] + steps[i:i + 2] + ['BWE'] + steps[i + 2:]


GAIN_SHADOW, LUMA_SHADOW = (0x1532668, 0x15326a0), (0x15328f0, 0x1532920)   # 0x10cad7c's shadows (reg_groups)
MWW = f'MWW:{GAIN_SHADOW[0]:#x}:{GAIN_SHADOW[1]:#x}:{LUMA_SHADOW[0]:#x}:{LUMA_SHADOW[1]:#x}:{1 << 16}'


def producers(settings):
    """RAM write watch on the gain and luma shadows from before the setting change through the shot."""
    _, scene, steps = shot('m70-tone', settings, exposure=M500)
    i = steps.index('SHOT')
    return ['R:100', MWW] + steps[1:i + 2] + ['MWE'] + steps[i + 2:]


TABLES = (0xB60000, 0xB68000)          # the firmware gain grid (0xb628d0, 25 x 0xc0) and its neighborhood
MWR = f'MW:{TABLES[0]:#x}:{TABLES[1]:#x}:{1 << 16}'


def table_reads(settings):
    """Read watch on the gain grid around the shot only."""
    _, scene, steps = shot('m70-tone', settings, exposure=M500)
    i = steps.index('SHOT')
    return steps[:i] + [MWR] + steps[i:i + 2] + ['MWE'] + steps[i + 2:]


GROUPS = {
    'writers': {
        'm71-w-chg-hl+2': ('A', 'm70-tone', around_change(3, 2)),
        'm71-w-chg-nr+2': ('A', 'm70-tone', around_change(5, 2)),
        'm71-w-shot-base': ('A', 'm70-tone', around_shot([])),
        'm71-w-shot-hl+2': ('A', 'm70-tone', around_shot(tab2(3, 2))),
        'm71-w-shot-nr+2': ('A', 'm70-tone', around_shot(tab2(5, 2))),
        'm71-w-shot-sh-2': ('A', 'm70-tone', around_shot(tab2(4, -2))),
    },
    'tables': {
        'm71-t-hl+1': ('A', 'm70-tone', table_reads(tab2(3, 1))),
        'm71-t-velvia-hl+1': ('A', 'm70-tone', table_reads(m70.film(3) + tab2(3, 1))),
        'm71-t-acros-sh-1': ('G', 'm70-tone', table_reads(m70.film(20) + tab2(4, -1))),
    },
    'producers': {
        'm71-p-hl+2': ('A', 'm70-tone', producers(tab2(3, 2))),
        'm71-p-nr+2': ('A', 'm70-tone', producers(tab2(5, 2))),
    },
}


def setup(qual, group):
    m70.GROUPS.update(GROUPS)
    m70.setup(qual, group)


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])
