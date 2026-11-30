# SPDX-License-Identifier: GPL-2.0-or-later
"""Read-only stock images rebuilt in memory from a registered update.

Every unit comes from the firmware's checked load map and must match its
recorded SHA-256. Addresses outside a loaded unit raise instead of reading as
zero, because the gaps are not known RAM contents.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[4]
INVERT = bytes(255 - value for value in range(256))
SOURCES = {'x100t-111': ('firmware/x100t/1.11', 'firmware/x100t/1.11/original/FPUPDATE.DAT'),
           'x70-110': ('firmware/x70/1.10', 'firmware/original/FPUPDATE.DAT')}


def method4(source):
    """Decode one method-4 LZ stream."""
    size, packed, pages, page_size, mode = struct.unpack_from('<5I', source)
    if page_size != 0x4000 or mode != 4 or pages != (packed + 0x3fff) // 0x4000 or packed > len(source):
        raise ValueError('Not a method-4 stream')
    data, position, out = source[20:packed], 0, bytearray()
    while position < len(data):
        control = data[position]
        position += 1
        if control < 0x80:
            if not control or position + control > len(data):
                raise ValueError('Bad method-4 literal')
            out += data[position:position + control]
            position += control
            continue
        if position >= len(data):
            raise ValueError('Truncated method-4 match')
        low = data[position]
        position += 1
        distance, length = ((control & 0x7f) << 4) | (low >> 4), low & 15
        if not distance or distance > len(out) or not length:
            raise ValueError('Bad method-4 match')
        for _ in range(length):
            out.append(out[-distance])
    if len(out) != size:
        raise ValueError('Method-4 size mismatch')
    return bytes(out)


@dataclass(frozen=True)
class Region:
    address: int
    data: bytes
    role: str

    def contains(self, address, size):
        return self.address <= address and address + size <= self.address + len(self.data)


class StockImage:
    def __init__(self, firmware_id, regions):
        self.firmware_id = firmware_id
        self.regions = tuple(sorted(regions, key=lambda region: region.address))

    def read(self, address, size):
        for region in self.regions:
            if region.contains(address, size):
                start = address - region.address
                return region.data[start:start + size]
        raise ValueError(f'{self.firmware_id}: {address:#x}+{size:#x} is outside every loaded unit')

    def has(self, address, size=1):
        return any(region.contains(address, size) for region in self.regions)

    def u16(self, address):
        return struct.unpack('<H', self.read(address, 2))[0]

    def u32(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]

    def cstring(self, address, limit=96):
        for region in self.regions:
            if region.contains(address, 1):
                start = address - region.address
                end = region.data.find(b'\0', start, start + limit)
                text = region.data[start:end] if end > start else b''
                return text.decode('latin1') if text and all(9 <= c < 127 for c in text) else None
        return None

    def code_regions(self):
        return [region for region in self.regions if region.role in ('resident', 'resident-module')]

    def find(self, pattern):
        """Every address holding `pattern` inside one loaded unit."""
        found = []
        for region in self.regions:
            at = region.data.find(pattern)
            while at >= 0:
                found.append(region.address + at)
                at = region.data.find(pattern, at + 1)
        return found


def load(firmware_id):
    directory, source = SOURCES[firmware_id]
    registered = json.loads((ROOT / directory / 'firmware.json').read_text())
    raw = (ROOT / source).read_bytes()
    if hashlib.sha256(raw).hexdigest() != registered['source']['sha256']:
        raise ValueError(f'{firmware_id}: update hash differs from the registry')
    plain = raw.translate(INVERT)
    plan = json.loads((ROOT / directory / 'sd-boot.json').read_text())['facts']['load_map']['value']
    regions = []
    for unit in plan['units']:
        item = unit['source']
        if not item['size']:
            continue
        offset = item['dat_offset']
        data = (method4(plain[offset:]) if item['compression'] == 'method4'
                else plain[offset:offset + item['size']])
        if len(data) != item['decoded_size']:
            raise ValueError(f"{firmware_id}: unit {unit['id']} size differs")
        if item.get('sha256') and hashlib.sha256(data).hexdigest() != item['sha256']:
            raise ValueError(f"{firmware_id}: unit {unit['id']} hash differs")
        regions.append(Region(unit['address'], data, unit['role']))
    return StockImage(firmware_id, regions)
