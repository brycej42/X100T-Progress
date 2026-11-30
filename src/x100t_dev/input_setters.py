# SPDX-License-Identifier: GPL-2.0-or-later
"""Identify ui_input_set_* routines by the stock trace name each one prints.

These setters share one instruction template, so code shape cannot tell them
apart: a same-code match can select a neighbor. Each setter's own trace format
string is the identity used here.
"""
from dataclasses import dataclass
import struct

from . import arm

PROLOGUES = (0xe92d4830, 0xe92d4818)
EPILOGUES = (0xe8bd8830, 0xe8bd8818)
TRACE_PREFIX = '\t$INPUT '
MAX_WORDS = 32


@dataclass(frozen=True)
class Setter:
    address: int
    trace: str
    base: int
    offset: int | None
    name_resolver: int


def decode(image, address):
    """The setter at `address`, or None when it is not this template."""
    if not image.has(address, 4 * MAX_WORDS) or image.u32(address) not in PROLOGUES:
        return None
    words = []
    for index in range(MAX_WORDS):
        word = image.u32(address + 4 * index)
        words.append(word)
        if word in EPILOGUES:
            break
    else:
        return None
    built = arm.constants(words)
    trace = next((text for register, value in built if register == 1
                  for text in [image.cstring(value)] if text and text.startswith(TRACE_PREFIX)), None)
    calls = [arm.bl_target(word, address + 4 * index) for index, word in enumerate(words)]
    calls = [target for target in calls if target is not None]
    stores = [store for store in map(arm.str_immediate, words) if store and store[0] == 4]
    bases = [value for register, value in built if register == 3]
    if trace is None or not calls or not bases:
        return None
    return Setter(address, trace[len(TRACE_PREFIX):].split(' ')[0], bases[-1], stores[-1][2] if stores else None, calls[0])


def scan(image):
    """Every template setter in resident code, keyed by trace name."""
    found = {}
    for region in image.code_regions():
        data, base = region.data, region.address
        for offset in range(0, len(data) - 3, 4):
            if struct.unpack_from('<I', data, offset)[0] in PROLOGUES:
                setter = decode(image, base + offset)
                if setter:
                    found.setdefault(setter.trace, []).append(setter)
    return found


def audit(target, reference, symbols):
    """Check each ui_input_set_* symbol against the reference routine's trace name."""
    located = scan(target)
    rows = []
    for name, symbol in sorted(symbols.items()):
        if not name.startswith('ui_input_set_') or symbol.get('kind') != 'function':
            continue
        wanted = decode(reference, symbol['reference_address'])
        actual = decode(target, symbol['address'])
        candidates = located.get(wanted.trace, []) if wanted else []
        rows.append(dict(symbol=name, recorded=symbol['address'], grade=symbol.get('grade'),
                         expected_trace=wanted.trace if wanted else None,
                         recorded_trace=actual.trace if actual else None,
                         correct=candidates[0].address if len(candidates) == 1 else None,
                         candidates=len(candidates),
                         status=('unverifiable' if not wanted or not actual else
                                 'ok' if wanted.trace == actual.trace else 'wrong')))
    return rows
