# SPDX-License-Identifier: GPL-2.0-or-later
import sys
from x100t_dev import menu_abi, stock_image
img=menu_abi.Image(stock_image.load(menu_abi.FIRMWARE).regions)
a,b=int(sys.argv[1],16),int(sys.argv[2],16)
while a<b:
    i=img.ins(a)
    print(hex(a), (i.mnemonic+' '+i.op_str) if i else '??'); a+=4
