# SPDX-License-Identifier: GPL-2.0-or-later
"""M81: disassemble X100T 1.11 stock ranges (read only). python reports/m81_tools/stock_disasm.py START END [START END ...]"""
import sys
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import capstone  # noqa: E402
from x100t_dev import stock_image  # noqa: E402
img = stock_image.load('x100t-111')
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
a = [int(v, 16) for v in sys.argv[1:]]
for s, e in zip(a[::2], a[1::2]):
    print('=====', hex(s), hex(e))
    for i in md.disasm(img.read(s, e - s), s):
        print('%#x: %s %s' % (i.address, i.mnemonic, i.op_str))
