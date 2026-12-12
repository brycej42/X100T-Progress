# SPDX-License-Identifier: GPL-2.0-or-later
"""M62: ARM disassembly (Capstone, word by word) of the instructions before each stock keyboard init/dispatch call and
of the init routine's entry, for the invocation contract. Read-only. Usage: python reports/m62_tools/keyboard_sites.py OUT.txt"""
import sys

import capstone

sys.path.insert(0, 'src')
from x100t_dev import stock_image  # noqa: E402

SITES = (0xfe4eb0, 0xfe4fa0, 0xfe8164, 0xfe84c8, 0xfe7110, 0xfe81e0, 0xfe8580)
ROUTINES = ((0x107c714, 40), (0xfe80e8, 60))


def dis(image, md, start, count):
    lines = []
    for i in range(count):
        pc = start + 4 * i
        word = image.read(pc, 4)
        got = list(md.disasm(word, pc))
        lines.append(f'{pc:#09x}: {word[::-1].hex()}  ' + (f'{got[0].mnemonic} {got[0].op_str}' if got else '.word'))
    return lines


def main():
    image = stock_image.load('x100t-111')
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    out = []
    for site in SITES:
        out.append(f'== call site {site:#x}')
        out += dis(image, md, site - 4 * 14, 16)
    for start, count in ROUTINES:
        out.append(f'== routine {start:#x}')
        out += dis(image, md, start, count)
    open(sys.argv[1], 'w').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
