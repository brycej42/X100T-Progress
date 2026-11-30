# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock bitmap key -> name, from the compare chain in 0x8b5cd0 (read only)."""
import json, re, sys
from x100t_dev import menu_abi, stock_image
img = menu_abi.Image(stock_image.load(menu_abi.FIRMWARE).regions)

def text(a):
    out = b''
    while len(out) < 64:
        b = img.word(a & ~3).to_bytes(4, 'little')[a & 3]
        if b == 0:
            break
        out += bytes([b]); a += 1
    return out.decode('latin1')

names, key = {}, None
for a in range(0x8b5cd0, 0x8fbf40, 4):
    i = img.ins(a)
    if i is None:
        continue
    s = i.mnemonic + ' ' + i.op_str
    m = re.match(r'(movw|mov) r3, #(0x[0-9a-f]+|\d+)$', s)
    if m:
        key = int(m.group(2), 0)
        continue
    m = re.match(r'ldreq r0, \[pc, #(0x[0-9a-f]+|\d+)\]', s)
    if m and key is not None:
        names[key] = text(img.word(a + 8 + int(m.group(1), 0)))
json.dump({hex(k): v for k, v in sorted(names.items())}, open(sys.argv[1], 'w'), indent=0)
print(len(names))
