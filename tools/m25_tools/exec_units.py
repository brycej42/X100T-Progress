# SPDX-License-Identifier: GPL-2.0-or-later
"""M25: load the X100T executable units named by the upstream fujimod boot-patch facts, with each unit's bytes
verified against the upstream SHA-256 (fails closed on any mismatch).

Units the project's stock_image already loads are taken from it; units it does not load (boot, overlay4a,
overlay4b, section_table) are sliced raw from the inverted DAT exactly as stock_image does. Offline only.
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, 'src')
from x100t_dev import stock_image

FW = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
UPSTREAM = Path('reports/m25-prov/upstream/fujimod_HEAD_x100t_111_boot-patch.generated.json')


class Unit:
    __slots__ = ('name', 'address', 'data', 'executable', 'source')

    def __init__(self, name, address, data, executable, source):
        self.name, self.address, self.data, self.executable, self.source = name, address, data, executable, source


def load_units(executable_only=True):
    up = json.loads(UPSTREAM.read_text())
    assert up['update_sha256'] == FW
    img = stock_image.load('x100t-111')
    _, source = stock_image.SOURCES['x100t-111']
    raw = (stock_image.ROOT / source).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FW, 'firmware hash mismatch'
    plain = raw.translate(stock_image.INVERT)
    regions = sorted(img.regions, key=lambda r: r.address)
    out = []
    for u in up['units']:
        if executable_only and not u['executable']:
            continue
        a, n = u['address'], u['size']
        data = None
        for r in regions:
            if r.address <= a and a + n <= r.address + len(r.data):
                data = bytes(r.data[a - r.address:a - r.address + n])
                src = 'stock_image:%s' % r.role
                break
        if data is None and u['compression'] == 'raw':
            data = plain[u['dat_offset']:u['dat_offset'] + n]
            src = 'dat_raw_slice'
        if data is None:
            raise RuntimeError('unit %s not loadable' % u['name'])
        if hashlib.sha256(data).hexdigest() != u['sha256']:
            raise RuntimeError('unit %s hash mismatch (fail closed)' % u['name'])
        out.append(Unit(u['name'], a, data, u['executable'], src))
    return out
