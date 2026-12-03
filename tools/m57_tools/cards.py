# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 migration cards: copies of kept emulator media (card.bin, nand.bin, packet.txt), each changed one way on the card
image only. The originals are never written. Disposable emulator card images; no camera.

  m56              M56's kept card (format 2 EFFECTS files, FILM BORDERS ON 35-TO-120), as it is
  m56-damaged      the same, its newest format 2 record damaged (one byte)
  m56-both         the same, both format 2 records damaged
  missing          build7 with both EFFECTS directory entries renamed: no settings file at all
  truncated        M57's kept card, its newest FXSETS file's length cut to 300 bytes in the directory
  future           M57's kept card, its newest FXSETS record marked version 4 (CRC kept valid)
"""
import json
import struct
import zlib
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m57-prov/cards'


def scan(medium, magic):
    """Sectors holding records with this magic, by generation, and the settings files' directory entries."""
    geometry = json.loads(medium.geometry())
    found, entries = {}, {}
    for sector in range(geometry['data_start'], geometry['data_start'] + 65536):
        block = bytes(medium.sector(sector))
        if block[:4] == magic:
            found[struct.unpack_from('<I', block, 8)[0]] = sector
        for name in (b'FXSETS  BIN', b'FXSETS  ALT', b'EFFECTS BIN', b'EFFECTS ALT'):
            at = block.find(name)
            if at >= 0 and at % 32 == 0:
                entries[name] = sector, at
    return found, entries


def copy(source, name, change):
    from fujimod._native.emulator import CardMedium
    target = OUT / name
    target.mkdir(parents=True, exist_ok=True)
    for part in ('nand.bin', 'packet.txt'):
        (target / part).write_bytes((source / part).read_bytes())
    medium = CardMedium.restored((source / 'card.bin').read_bytes())
    note = change(medium)
    (target / 'card.bin').write_bytes(medium.to_bytes())
    (target / 'change.json').write_text(json.dumps(dict(source=str(source.relative_to(DEV)), change=note), indent=1) + '\n')
    return target


def edit(medium, sector, fn):
    block = bytearray(medium.sector(sector))
    fn(block)
    medium.write_sectors(sector, bytes(block))


def damage(magic, which):
    def change(medium):
        found, _ = scan(medium, magic)
        chosen = sorted(found)[-1:] if which == 'newest' else sorted(found)
        for generation in chosen:
            edit(medium, found[generation], lambda b: b.__setitem__(100, b[100] ^ 0xff))
        return dict(damaged=chosen, generations=sorted(found))
    return change


def rename(medium):
    _, entries = scan(medium, b'FXS2')
    for name in (b'EFFECTS BIN', b'EFFECTS ALT'):
        sector, at = entries[name]
        edit(medium, sector, lambda b: b.__setitem__(slice(at, at + 1), b'Z'))
    return dict(renamed=['EFFECTS.BIN', 'EFFECTS.ALT'])


def newest_fxsets(medium):
    found, entries = scan(medium, b'FXST')
    generation = max(found)
    sector = found[generation]
    # The newest record's file: the entry whose first cluster holds that sector.
    geometry = json.loads(medium.geometry())
    per = geometry.get('sectors_per_cluster', 64)
    cluster = (sector - geometry['data_start']) // per + 2
    for name in (b'FXSETS  BIN', b'FXSETS  ALT'):
        s, at = entries[name]
        block = bytes(medium.sector(s))
        first = struct.unpack_from('<H', block, at + 26)[0] | struct.unpack_from('<H', block, at + 20)[0] << 16
        if first == cluster:
            return generation, sector, name, (s, at)
    raise ValueError('no directory entry for the newest FXSETS record')


def truncate(medium):
    generation, _, name, (s, at) = newest_fxsets(medium)
    edit(medium, s, lambda b: b.__setitem__(slice(at + 28, at + 32), struct.pack('<I', 300)))
    return dict(truncated=name.decode(), generation=generation, length=300)


def future(medium):
    generation, sector, name, _ = newest_fxsets(medium)

    def mark(b):
        b[4:8] = struct.pack('<I', 4)
        b[508:512] = struct.pack('<I', zlib.crc32(bytes(b[:508])))
    edit(medium, sector, mark)
    return dict(future=name.decode(), generation=generation, version=4)


def prepare():
    m56, m57, build7 = RUNS / 'm56-n-keep', RUNS / 'm57-n-keep', RUNS / 'build7'
    return {
        'm56': copy(m56, 'm56', lambda medium: dict(unchanged=True)),
        'm56-damaged': copy(m56, 'm56-damaged', damage(b'FXS2', 'newest')),
        'm56-both': copy(m56, 'm56-both', damage(b'FXS2', 'both')),
        'missing': copy(build7, 'missing', rename),
        'truncated': copy(m57, 'truncated', truncate),
        'future': copy(m57, 'future', future),
    }


if __name__ == '__main__':
    for key, path in prepare().items():
        print(key, (path / 'change.json').read_text())
