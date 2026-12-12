# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 lifecycle evidence: the FUJIMOD settings files of each kept card, as raw bytes (SHA-256, format, generation,
values of the current set). Read only; emulator card images only."""
import hashlib
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS  # noqa: E402

CARDS = ('m57-m-m56-save', 'm58-l-migrated-change', 'm58-l-migrated-cold')
OUT = DEV / 'reports/m58-prov/lifecycle.json'


def files(directory):
    from fujimod._native import emulator as native
    medium = native.CardMedium.restored((directory / 'card.bin').read_bytes())
    out = {}

    def walk(nodes):
        for node in nodes:
            if node['kind'] == 'directory':
                walk(node['children'])
            elif node['path'].upper().split('/')[-1].split('.')[0] in ('EFFECTS', 'FXSETS'):
                out[node['path'][1:]] = bytes(medium.read(node['path']))
    tree = medium.tree()
    walk(json.loads(tree) if isinstance(tree, str) else tree)
    return out


def describe(data):
    d = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if data[:4] == b'FXST':
        magic, version, generation, size, sets, set_bytes, count, _ = struct.unpack_from('<8I', data)
        current = 32 + 7 * set_bytes
        d.update(format=version, generation=generation, values_count=count,
                 current=list(data[current + 4:current + 4 + count]))
    elif data[:4] == b'FXS2':
        d.update(format=2, generation=struct.unpack_from('<I', data, 8)[0])
    return d


def main():
    report = {run: {path: describe(data) for path, data in sorted(files(RUNS / run).items())} for run in CARDS}
    OUT.write_text(json.dumps(report, indent=1) + '\n')
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
