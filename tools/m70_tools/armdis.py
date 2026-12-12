# SPDX-License-Identifier: GPL-2.0-or-later
"""M70: read-only disassembly of X100T 1.11 stock code from the verified stock image (src/x100t_dev/stock_image.py).

    python reports/m70_tools/armdis.py ADDR [COUNT] [--thumb]

Prints COUNT instructions (default 80) from ADDR, ARM unless --thumb, with literal-pool words resolved for
`ldr rX, [pc, #n]`. Static evidence only."""
import sys
from pathlib import Path

import capstone

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402

_IMAGE = None


def image():
    global _IMAGE
    if _IMAGE is None:
        _IMAGE = stock_image.load('x100t-111')
    return _IMAGE


def listing(address, count=80, thumb=False):
    img = image()
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB if thumb else capstone.CS_MODE_ARM)
    md.detail = False
    data = img.read(address, count * 4)
    out = []
    for ins in md.disasm(data, address):
        text = f'{ins.address:#09x}  {ins.mnemonic:8s} {ins.op_str}'
        if ins.mnemonic.startswith('ldr') and '[pc, #' in ins.op_str:
            off = int(ins.op_str.split('#')[-1].rstrip(']'), 0)
            lit = (ins.address + (4 if thumb else 8) + off) & ~3
            if img.has(lit, 4):
                text += f'    ; ={img.u32(lit):#x}'
        out.append(text)
        if len(out) >= count:
            break
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    print('\n'.join(listing(int(args[0], 0), int(args[1]) if len(args) > 1 else 80, '--thumb' in sys.argv)))
