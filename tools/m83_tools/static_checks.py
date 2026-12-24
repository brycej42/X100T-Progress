# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Tracks H and I (X100T_M83_NOISE_REDUCTION.md, X100T_M83_CUSTOM_SETTINGS_BKT.md): static checks of three upstream
field claims against the verified X100T 1.11 image (stock_image.load), read only. ARM words only, decoded by hand for the
few patterns used (movw/movt pairs, ldr/ldrb/ldrh/str/strb/strh immediate offsets).

  nr      every load or store at ui_input_settings (0xca2704) + 0x48c, the NR field (a private upstream change: 0xca2b90)
  drive   the menu node 0xa9f944 that a private upstream change names as menu_tree_roots[0x77]: its words, and whether the root table
          0xb5929c is in the image (a RAM table fills at boot; the boot peek is a separate run)
  count   every ldrh at +0x3c from a base built as X + 0x1680 (the still-stage capture counter +0x16bc, a private upstream change)

    python reports/m83_tools/static_checks.py           (writes reports/m83-prov/static/checks.json)"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, PROV  # noqa: E402  (installs the guard)

sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image  # noqa: E402

BASE, NR = 0xca2704, 0x48c


def words(image):
    for region in image.code_regions():
        data = region.data
        for i in range(0, len(data) - 3, 4):
            yield region.address + i, struct.unpack_from('<I', data, i)[0]


def movw(w):
    if w & 0x0ff00000 == 0x03000000 and w >> 28 == 0xe:
        return (w >> 12) & 15, ((w >> 4) & 0xf000) | (w & 0xfff)


def movt(w):
    if w & 0x0ff00000 == 0x03400000 and w >> 28 == 0xe:
        return (w >> 12) & 15, ((w >> 4) & 0xf000) | (w & 0xfff)


def mem_imm(w):
    """ldr/str/ldrb/strb (imm12) and ldrh/strh/ldrsb/ldrsh (imm8 split): (load, size, rn, rt, offset) or None."""
    cond = w >> 28
    if cond == 0xf:
        return None
    if w & 0x0e000000 == 0x04000000 and w & (1 << 24):            # single data transfer, pre-indexed, immediate
        off = w & 0xfff
        return (bool(w & (1 << 20)), 1 if w & (1 << 22) else 4, (w >> 16) & 15, (w >> 12) & 15,
                off if w & (1 << 23) else -off)
    if w & 0x0e400090 == 0x00400090 and w & (1 << 24) and w & 0x60:    # halfword/signed, immediate
        off = ((w >> 4) & 0xf0) | (w & 0xf)
        return (bool(w & (1 << 20)), 2, (w >> 16) & 15, (w >> 12) & 15, off if w & (1 << 23) else -off)
    return None


def add_imm(w):
    if w & 0x0fe00000 == 0x02800000 and w >> 28 != 0xf:
        rot, imm = (w >> 8) & 15, w & 0xff
        value = (imm >> (2 * rot) | imm << (32 - 2 * rot)) & 0xffffffff if rot else imm
        return (w >> 12) & 15, (w >> 16) & 15, value


def main():
    image = stock_image.load('x100t-111')
    ws = list(words(image))
    nr, count = [], []
    for i, (address, w) in enumerate(ws):
        lo = movw(w)
        if lo and lo[1] == BASE & 0xffff:
            for j in range(i + 1, min(i + 4, len(ws))):
                hi = movt(ws[j][1])
                if hi and hi[0] == lo[0] and hi[1] == BASE >> 16:
                    for k in range(j + 1, min(j + 40, len(ws))):
                        m = mem_imm(ws[k][1])
                        if m and m[2] == lo[0] and m[4] == NR:
                            nr.append(dict(base=hex(address), at=hex(ws[k][0]), load=m[0], size=m[1], word=hex(ws[k][1])))
                    break
        a = add_imm(w)
        if a and a[2] == 0x1680:
            for k in range(i + 1, min(i + 4, len(ws))):
                m = mem_imm(ws[k][1])
                if m and m[2] == a[0] and m[1] == 2 and m[4] == 0x3c:
                    count.append(dict(add=hex(address), at=hex(ws[k][0]), load=m[0], word=hex(ws[k][1])))
    node = 0xa9f944
    drive = dict(node=hex(node), in_image=image.has(node, 0x40),
                 words=[hex(image.u32(node + 4 * i)) for i in range(16)] if image.has(node, 0x40) else None,
                 root_table=hex(0xb5929c), root_table_in_image=image.has(0xb5929c + 4 * 0x77, 4),
                 root_entry=hex(image.u32(0xb5929c + 4 * 0x77)) if image.has(0xb5929c + 4 * 0x77, 4) else None)
    out = dict(nr=nr, count=count, drive=drive)
    (PROV / 'static').mkdir(parents=True, exist_ok=True)
    (PROV / 'static' / 'checks.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:3000])


if __name__ == '__main__':
    main()
