# SPDX-License-Identifier: GPL-2.0-or-later
"""Measure how much X70 analysis transfers to X100T, from the two function lists.

A pair is accepted only when a masked function body occurs exactly once in each
firmware. Masking removes branch and constant fields, so a match is shape evidence:
template-generated families share a shape and are rejected here as non-unique, and
callers must still check identity (see input_setters.py) before renaming anything.
"""
import csv
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct

from . import stock_image
from .film_tables import mask
from .stock_image import ROOT

X70_FUNCTIONS = ROOT / 'research/decompiled-display-transitions/functions.tsv'
X100T_FUNCTIONS = ROOT / '.tools/corpus/x100t-111/functions.tsv'
SYMBOLS = ROOT / 'decomp/app/symbols'
MIN_WORDS = 6


def x70_functions():
    with X70_FUNCTIONS.open() as file:
        rows = list(csv.reader(file, delimiter='\t'))
    return [(int(row[0], 16), int(row[1], 16) + 1) for row in rows if re.fullmatch('[0-9a-f]{8}', row[0])]


def x100t_functions():
    with X100T_FUNCTIONS.open() as file:
        return [(int(row['entry'], 16), int(row['end'], 16) + 1) for row in csv.DictReader(file, delimiter='\t')]


def names():
    """Readable X70 names from the decomp symbol files; FUN_ placeholders are skipped."""
    found = {}
    for path in SYMBOLS.glob('*.txt'):
        for line in path.read_text(errors='replace').splitlines():
            parts = line.split()
            if len(parts) >= 2 and re.fullmatch('[0-9a-f]{8}', parts[0]) and not parts[1].startswith('FUN_'):
                found[int(parts[0], 16)] = parts[1]
    return found


def signature(image, begin, end):
    size = (end - begin) & ~3
    if size < 4 * MIN_WORDS or not image.has(begin, size):
        return None
    words = struct.unpack(f'<{size // 4}I', image.read(begin, size))
    return hashlib.sha256(b''.join(mask(word).to_bytes(4, 'little') for word in words)).digest()


def index(image, functions):
    table = defaultdict(list)
    for begin, end in functions:
        key = signature(image, begin, end)
        if key:
            table[key].append(begin)
    return table


def build():
    x70, x100t = stock_image.load('x70-110'), stock_image.load('x100t-111')
    source, target = index(x70, x70_functions()), index(x100t, x100t_functions())
    pairs = {source[key][0]: target[key][0] for key in source
             if key in target and len(source[key]) == 1 and len(target[key]) == 1}
    labels = names()
    return dict(x70_functions=len(x70_functions()), x100t_functions=len(x100t_functions()),
                x70_indexed=sum(map(len, source.values())), x100t_indexed=sum(map(len, target.values())),
                shared_shape_groups=sum(key in target for key in source),
                unique_pairs=len(pairs), named_x70=len(labels),
                named_pairs=sum(address in labels for address in pairs),
                pairs={hex(a): dict(x100t=hex(b), name=labels.get(a)) for a, b in sorted(pairs.items())})


def main():
    report = build()
    output = ROOT / '.tools/x100t-dev/reports/function-map.json'
    output.write_text(json.dumps(report, indent=0))
    print(json.dumps({key: value for key, value in report.items() if key != 'pairs'}, indent=1))


if __name__ == '__main__':
    main()
