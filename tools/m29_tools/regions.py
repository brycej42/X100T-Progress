# SPDX-License-Identifier: GPL-2.0-or-later
"""M29 Gate 1: the memory regions every M29+ tool uses. One definition, no copies.

RETAINED   [0x004D0000, 0x00600000)  the unchecked candidate (0x130000 = 1,245,184 bytes). NOT proven safe.
EXCLUDED   [0x00600000, 0x00640000)  stock-covered hazard (0x40000 = 262,144 bytes): stock X100T 1.11 loads its
                                     language text bank here from NAND (table 0xaecfb8, M28/M29). Never call it safe.
RETIRED    [0x004D0000, 0x00640000)  the M14-M28 candidate; kept only so historical records stay reproducible."""
RETAINED = (0x004D0000, 0x00600000)
EXCLUDED = (0x00600000, 0x00640000)
RETIRED = (0x004D0000, 0x00640000)
DMA_ALIAS = 0x40000000


def classify(lo, hi):
    """A byte range [lo, hi): OVERLAP_RETAINED if it touches the candidate, else STOCK_COVERED_HAZARD if it touches the
    excluded bank, else OUTSIDE. A range in the hazard is never reported as safe."""
    if lo < RETAINED[1] and hi > RETAINED[0]:
        return 'OVERLAP_RETAINED'
    if lo < EXCLUDED[1] and hi > EXCLUDED[0]:
        return 'STOCK_COVERED_HAZARD'
    return 'OUTSIDE'
