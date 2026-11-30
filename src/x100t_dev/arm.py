# SPDX-License-Identifier: GPL-2.0-or-later
"""The few A32 forms these checks decode, each matched exactly."""


def bl_target(word, address):
    if word & 0xff000000 != 0xeb000000:
        return None
    offset = word & 0xffffff
    if offset >> 23:
        offset -= 1 << 24
    return address + 8 + 4 * offset


def movw(word):
    return ((word >> 12) & 15, ((word >> 4) & 0xf000) | (word & 0xfff)) if word & 0xfff00000 == 0xe3000000 else None


def movt(word):
    return ((word >> 12) & 15, ((word >> 4) & 0xf000) | (word & 0xfff)) if word & 0xfff00000 == 0xe3400000 else None


def str_immediate(word):
    """(source, base, offset) of a positive-offset word store."""
    return ((word >> 12) & 15, (word >> 16) & 15, word & 0xfff) if word & 0xfff00000 == 0xe5800000 else None


def constants(words):
    """Register constants built by adjacent MOVW/MOVT pairs, in order."""
    pending, found = {}, []
    for word in words:
        low, high = movw(word), movt(word)
        if low:
            pending[low[0]] = low[1]
        elif high and high[0] in pending:
            found.append((high[0], pending[high[0]] | high[1] << 16))
    return found
