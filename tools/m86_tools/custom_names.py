# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 17 (X100T_M86_RECIPES.md): names for C1-C7. HOST ONLY prototype of the file, its rules and its fallbacks.

FUJIMOD/CNAMES.BIN, 160 bytes: 'XCNM', version 1, generation, seven 16-byte names, zeros, CRC-32. The settings file keeps
its format (its 52 reserved bytes cannot hold seven names). A name is 1-15 characters from the stock keyboard's set
(A-Z, 0-9, '-', '.', space; X100T_M61_NATIVE_KEYBOARD.md), without leading or trailing spaces. An empty name shows stock's
CUSTOM n. A missing, short, corrupt or later-version file shows every stock name and is never overwritten by reading it;
one name with a character outside the set shows stock's name for that slot alone."""
import struct
import zlib

SLOTS, NAME, SIZE = 7, 16, 160
CHARACTERS = frozenset('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. ')
MAGIC, VERSION = b'XCNM', 1


def valid(name):
    return 0 < len(name) < NAME and set(name) <= CHARACTERS and name == name.strip()


class Names:
    def __init__(self, names=None, generation=0):
        self.names, self.generation = list(names or [''] * SLOTS), generation

    def shown(self, slot):
        return self.names[slot] or f'CUSTOM {slot + 1}'

    def rename(self, slot, name):
        if name and not valid(name):
            raise ValueError(f'{name!r} is not a name the camera can show')
        self.names[slot] = name

    def copy(self, source, target):
        """COPY moves settings, not the label: two slots with one name could not be told apart."""

    def reset(self, slot):
        self.names[slot] = ''

    def save(self):
        self.generation += 1
        body = MAGIC + struct.pack('<II', VERSION, self.generation) + b''.join(n.encode('ascii').ljust(NAME, b'\0') for n in self.names)
        body = body.ljust(SIZE - 4, b'\0')
        return body + struct.pack('<I', zlib.crc32(body))

    @classmethod
    def load(cls, data):
        if not data or len(data) != SIZE or data[:4] != MAGIC or struct.unpack('<I', data[-4:])[0] != zlib.crc32(data[:-4]):
            return cls()
        version, generation = struct.unpack_from('<II', data, 4)
        if version != VERSION:
            return cls()
        names = [data[12 + NAME * i:12 + NAME * (i + 1)].split(b'\0')[0].decode('latin-1') for i in range(SLOTS)]
        return cls([n if valid(n) else '' for n in names], generation)
