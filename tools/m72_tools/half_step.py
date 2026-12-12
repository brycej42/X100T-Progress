# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: the half-step tone contract, written apart from mod/x100t_tone.c (X100T_M72_HALF_STEP_TONE.md). Read only.

A level is -2..+2 in half steps. An integer level reads the stock grid entry (reports/m71_tools/gain_grid.py). A half
level mixes its lower and upper integer neighbors' entries per field with stock's blend rule 0x109bf18 at t = 64. With
both controls at half steps the HL mix is taken at the lower and the upper SH level, then those two are mixed.
`split` gives the stock anchor (the lower neighbor, which stock stores) and the mod's half value (1-4 for -1.5, -0.5,
+0.5, +1.5; 0 for an integer). `words_to_fields` decodes the still engine's gain table FFF44108-130 (11 words, two
13-bit fields each), as M71 did."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m71_tools.gain_grid import blend, key  # noqa: E402

HALVES = {1: -1.5, 2: -0.5, 3: 0.5, 4: 1.5}
LEVELS = [x / 2 for x in range(-4, 5)]
GAIN_WORDS = range(0xFFF44108, 0xFFF44134, 4)


def split(level):
    if level == int(level):
        return int(level), 0
    return int(level - 0.5), {v: k for k, v in HALVES.items()}[level]


def independent(rows, hl, sh, variant, block=0):
    """block 0 (keys 0-99) or 100 (keys 100-199, the same layout; Velvia shoots from it, M72 batch 5)."""
    def hl_mix(s):
        if hl == int(hl):
            return rows[block + key(int(hl), s, variant)]
        return blend(rows[block + key(int(hl - 0.5), s, variant)], rows[block + key(int(hl + 0.5), s, variant)], 64)
    if sh == int(sh):
        return hl_mix(int(sh))
    return blend(hl_mix(int(sh - 0.5)), hl_mix(int(sh + 0.5)), 64)


def words_to_fields(words):
    out = []
    for w in words:
        out += [w & 0x1FFF, (w >> 16) & 0x1FFF]
    return out
