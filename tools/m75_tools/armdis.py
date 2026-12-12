# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: disassemble the verified X100T 1.11 image (or the X70 ELF with --x70), read only.
    python reports/m75_tools/armdis.py [--x70] ADDRESS COUNT"""
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(DEV / 'reports'))
import capstone  # noqa: E402


def words_at(address, count, x70=False):
    if x70:
        from m71_tools import match as m71
        regions, _ = m71.x70_image()
        for base, words in regions:
            if base <= address < base + 4 * len(words):
                i = (address - base) // 4
                return struct.pack('<%dI' % count, *words[i:i + count])
        raise KeyError(hex(address))
    from x100t_dev import stock_image
    img = stock_image.load('x100t-111')
    return b''.join(struct.pack('<I', img.u32(address + 4 * k)) for k in range(count))


def main():
    args = sys.argv[1:]
    x70 = args[0] == '--x70'
    if x70:
        args = args[1:]
    address, count = int(args[0], 0), int(args[1], 0)
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    data = words_at(address, count, x70)
    for i in md.disasm(data, address):
        print('%08x  %08x  %s %s' % (i.address, struct.unpack('<I', i.bytes)[0], i.mnemonic, i.op_str))


if __name__ == '__main__':
    main()
