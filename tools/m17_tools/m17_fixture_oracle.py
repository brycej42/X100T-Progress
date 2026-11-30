# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 17 Phase B: an independent reference decoder for the exact ARM encodings used by the synthetic fixtures.
It is implemented from the ARMv7 ARM encoding fields directly, NOT from Capstone's tables, so it can catch a wrong
mode/width/shift/condition/writeback in the production path. Used only on fixtures; fail closed on disagreement.
"""

COND = ['eq', 'ne', 'cs', 'cc', 'mi', 'pl', 'vs', 'vc', 'hi', 'ls', 'ge', 'lt', 'gt', 'le', 'al', 'nv']


def decode(word):
    """Decode one 32-bit ARM word for the fixture subset. Returns a dict or {'mnemonic':'?'} if unsupported."""
    w = word & 0xFFFFFFFF
    cond = COND[(w >> 28) & 0xF]
    op = (w >> 25) & 0x7
    # Data-processing immediate (op==0b001): MOV/MOVW/MOVT/ADD/SUB/AND/ORR immediate
    if (w >> 25) & 0x7 == 0b001:
        opc = (w >> 21) & 0xF
        rd = (w >> 12) & 0xF
        rn = (w >> 16) & 0xF
        imm12 = w & 0xFFF
        rot = (imm12 >> 8) * 2
        imm = ((imm12 & 0xFF) >> rot) | ((imm12 & 0xFF) << (32 - rot)) & 0xFFFFFFFF if rot else (imm12 & 0xFF)
        # MOVW / MOVT use a different sub-encoding
        if (w >> 20 & 0xFF) == 0x30:  # MOVW
            imm16 = ((w >> 16 & 0xF) << 12) | (w & 0xFFF)
            return dict(mnemonic='movw', cond=cond, rd=rd, imm=imm16)
        if (w >> 20 & 0xFF) == 0x34:  # MOVT
            imm16 = ((w >> 16 & 0xF) << 12) | (w & 0xFFF)
            return dict(mnemonic='movt', cond=cond, rd=rd, imm=imm16)
        names = {0x4: 'add', 0x2: 'sub', 0xd: 'mov', 0x0: 'and', 0xc: 'orr', 0x1: 'eor'}
        if opc in names:
            return dict(mnemonic=names[opc], cond=cond, rd=rd, rn=rn, imm=imm)
    # Load/store immediate (op==0b010)
    if (w >> 26 & 0x3) == 0b01 and (w >> 25 & 1) == 0:
        p = (w >> 24) & 1
        u = (w >> 23) & 1
        b = (w >> 22) & 1
        wb = (w >> 21) & 1
        ld = (w >> 20) & 1
        rn = (w >> 16) & 0xF
        rt = (w >> 12) & 0xF
        imm12 = w & 0xFFF
        disp = imm12 if u else -imm12
        return dict(mnemonic=('ldr' if ld else 'str') + ('b' if b else ''), cond=cond, rt=rt, rn=rn,
                    disp=disp, width=1 if b else 4, pre=bool(p), writeback=bool(wb or not p), index_reg=None)
    # Load/store register offset (op==0b011)
    if (w >> 26 & 0x3) == 0b01 and (w >> 25 & 1) == 1 and (w >> 4 & 1) == 0:
        p = (w >> 24) & 1
        u = (w >> 23) & 1
        b = (w >> 22) & 1
        ld = (w >> 20) & 1
        rn = (w >> 16) & 0xF
        rt = (w >> 12) & 0xF
        rm = w & 0xF
        shift = (w >> 7) & 0x1F
        return dict(mnemonic=('ldr' if ld else 'str') + ('b' if b else ''), cond=cond, rt=rt, rn=rn,
                    index_reg=rm, shift=shift, sign=1 if u else -1, width=1 if b else 4, pre=bool(p))
    # CMP immediate
    if (w >> 20 & 0xFF) == 0x35:
        return dict(mnemonic='cmp', cond=cond, rn=(w >> 16) & 0xF, imm=w & 0xFF)
    return dict(mnemonic='?', raw=hex(w))
