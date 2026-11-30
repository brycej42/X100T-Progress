# SPDX-License-Identifier: GPL-2.0-or-later
"""Locate X70 film key tables in another firmware from the code that loads them.

A table is accepted only when its reference window in X70 code matches target
code with every immediate, literal offset and branch displacement masked, and
all matched references agree on one target address. Table addresses are never
translated by a fixed delta.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import struct

from . import arm

WINDOW = 14
TABLES = (0x1445DEC, 0x1445E70, 0x1445F10, 0x1445FA0, 0x1445FB4, 0x1446210, 0x1446288, 0x1446378,
          0x1446DE4, 0x1446DF8, 0x14474E4, 0x1447E94, 0x144802C, 0x1448408, 0x14485FC, 0x1448854,
          0x1448B7C, 0x1448F08)


def mask(word):
    """An instruction with its address-dependent or layout-dependent fields removed."""
    if word & 0x0f000000 in (0x0a000000, 0x0b000000):
        return word & 0xff000000
    if word & 0x0ff00000 in (0x03000000, 0x03400000):
        return word & 0xfff0f000
    if word & 0x0f7f0000 == 0x051f0000:
        return word & 0xfffff000
    return word


def words_of(region):
    return struct.unpack(f'<{len(region.data) // 4}I', region.data[:len(region.data) // 4 * 4])


def references(image, wanted):
    """{table: [(address of MOVT, register)]} for MOVW/MOVT constant loads in resident code."""
    found = defaultdict(list)
    for region in image.code_regions():
        words = words_of(region)
        for index in range(1, len(words)):
            high = arm.movt(words[index])
            if not high:
                continue
            for back in range(1, 5):
                low = arm.movw(words[index - back]) if index >= back else None
                if low and low[0] == high[0]:
                    value = low[1] | high[1] << 16
                    if value in wanted:
                        found[value].append((region.address + 4 * index, high[0], back))
                    break
    return found


@dataclass(frozen=True)
class Located:
    source: int
    target: int | None
    matched_sites: int
    total_sites: int
    conflicting: tuple


class MaskedIndex:
    """Target code positions keyed by a masked instruction window prefix."""

    def __init__(self, image):
        self.image = image
        self.positions = defaultdict(list)
        for region in image.code_regions():
            masked = [mask(word) for word in words_of(region)]
            for index in range(len(masked) - 3):
                self.positions[tuple(masked[index:index + 4])].append((region, index, masked))

    def matches(self, signature):
        for region, index, masked in self.positions.get(tuple(signature[:4]), ()):
            if masked[index:index + len(signature)] == signature:
                yield region, index


def constant_at(region, index, offset, back):
    words = words_of_cached(region)
    high, low = arm.movt(words[index + offset]), arm.movw(words[index + offset - back])
    return low[1] | high[1] << 16 if high and low and high[0] == low[0] else None


_WORDS = {}


def words_of_cached(region):
    if id(region) not in _WORDS:
        _WORDS[id(region)] = words_of(region)
    return _WORDS[id(region)]


def locate(reference, target, tables=TABLES):
    sites = references(reference, set(tables))
    index = MaskedIndex(target)
    located = {}
    for table in tables:
        votes = Counter()
        for address, _register, back in sites.get(table, ()):
            start = address - 4 * (WINDOW // 2)
            if not reference.has(start, 4 * WINDOW):
                continue
            signature = [mask(reference.u32(start + 4 * i)) for i in range(WINDOW)]
            hits = {constant_at(region, position, WINDOW // 2, back)
                    for region, position in index.matches(signature)}
            hits.discard(None)
            if len(hits) == 1:
                votes[hits.pop()] += 1
        chosen = votes.most_common(1)[0][0] if len(votes) == 1 else None
        located[table] = Located(table, chosen, sum(votes.values()), len(sites.get(table, ())),
                                 tuple(sorted(votes)) if len(votes) > 1 else ())
    return located
