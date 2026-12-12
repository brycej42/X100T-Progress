# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: the M71 cross-body matcher (reports/m71_tools/match.py, unchanged) run on the tone-key selection routines decoded
in M73 (X100T_M73_TONE_TABLE_VARIANTS.md, X100T_M73_EXR2_RECONCILIATION.md). Read only.

    python reports/m73_tools/match_keys.py OUT.json

A hit is a probable structural match only. A verified semantic match also needs the X70 symbol (from the X70 ELF and
decomp, read only) and caller, constant and data-reference evidence; nothing here is installed as a hook."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m71_tools import match  # noqa: E402

match.TARGETS = {
    0x947ad0: 'adjustment-data byte lookup (id -> cfg byte)',
    0x109bf8c: 'tone key from code and DR variant (u16 table 0x1438200)',
    0x109c0fc: 'tone code from mode, HL and SH (u16 table 0x14385cc)',
    0x109c594: 'tone key dispatcher (mode rows 0x1437e08 / 0x1437bd4 / 0x1437a10)',
    0x109bfe0: 'two-code key blend (tables 0x1437e6c / 0x1437a24)',
    0x9e0988: 'state row getter (+0x144, +0xdc, +0x1d8, +0x1dc)',
    0x9e0cac: 'state DR variant getter (+0x158, +0x1a0, +0x230)',
    0x93b4cc: 'tone gain grid lookup (M71 target, positive reference)',
}

if __name__ == '__main__':
    match.main(sys.argv[1])
