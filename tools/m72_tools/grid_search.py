# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: search a firmware image for the X100T tone-grid layout (X100T_M72_EXR2_RESEARCH_EXPANSION.md). Read only.

    python reports/m72_tools/grid_search.py OUT.json

The X100T 1.11 grid (0xb6289c, M71) is a run of 48-byte entries {u32 key, 22 x u16}, keys 0, 1, 2, ... ascending from 0,
each field a 13-bit gain (0x040-0x1fff) and field 21 equal to 0x200. This scans every 4-byte-aligned
offset of each loadable segment for at least 100 consecutive such entries, in the verified X100T image (positive control:
it must find exactly 0xb6289c) and in the private upstream repository's X70 1.10 ELF (read only). For each hit: the address, entry count, the
count word if one follows the run, the first entries, and every literal-pool word equal to the base (code references)."""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(DEV / 'reports'))
from x100t_dev import stock_image  # noqa: E402
from m71_tools.match import x70_image  # noqa: E402

MIN = 100


def entries_at(data, off):
    n = 0
    while off + 48 * (n + 1) <= len(data):
        key, *fields = struct.unpack_from('<I22H', data, off + 48 * n)
        if key != n or fields[21] != 0x200 or not all(0x40 <= f <= 0x1FFF for f in fields):
            break
        n += 1
    return n


def scan(segments):
    out = []
    for base, data in segments:
        off = 0
        while off + 48 * MIN <= len(data):
            if struct.unpack_from('<I', data, off)[0] == 0 and entries_at(data, off) >= MIN:
                n = entries_at(data, off)
                out.append((base + off, n, data, off))
                off += 48 * n
            else:
                off += 4
    return out


def refs(segments, value):
    found = []
    for base, data in segments:
        words = struct.unpack('<%dI' % (len(data) // 4), data[:len(data) // 4 * 4])
        found += [hex(base + 4 * i) for i, w in enumerate(words) if w == value]
    return found


def report(segments):
    rows = []
    for addr, n, data, off in scan(segments):
        first = [list(struct.unpack_from('<I22H', data, off + 48 * k)) for k in (0, 1, 20, 99)]
        rows.append(dict(address=hex(addr), keys_0_up=n, first_entries=first, literal_refs=refs(segments, addr)))
    return rows


def main(out):
    img = stock_image.load('x100t-111')
    x100t = [(r.address, r.data) for r in img.regions]
    words, _ = x70_image()
    x70 = [(base, struct.pack('<%dI' % len(w), *w)) for base, w in words]
    res = dict(x100t=report(x100t), x70=report(x70))
    Path(out).write_text(json.dumps(res, indent=1))
    for body in ('x100t', 'x70'):
        print(body, [(r['address'], r['keys_0_up'], r['literal_refs'][:4]) for r in res[body]])


if __name__ == '__main__':
    main(sys.argv[1])
