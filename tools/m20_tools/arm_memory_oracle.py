# SPDX-License-Identifier: GPL-2.0-or-later
"""Independent ARM memory-effect oracle (M20 Gate C).

Classifies memory effects from INSTRUCTION ENCODING FIELDS ONLY. It must NOT consult Capstone's operand
array, operand count, or MEM-operand position. Capstone is used elsewhere only for secondary cross-check.

Covers A32 (the state the M19 census decodes) fully for the memory-instruction classes, and a Thumb subset
for synthetic coverage. Every recognized memory class fills MemEffect records; unrecognized but potentially
memory-affecting encodings are flagged unknown_mem_semantics so census closure can account for them.

Encoding references: ARM Architecture Reference Manual (ARMv7-A/R), A32 and T32 instruction encodings.
"""
from .memory_effect_schema import (MemEffect, DecodedWord, READ, WRITE, RMW,
                                    OFFSET, PRE_INDEX, POST_INDEX, LITERAL, BLOCK, NONE_ADDR,
                                    BASE_REG, BASE_PC, BASE_SP)

AL = 0xE  # always condition
PC, SP = 15, 13


def _popcount(x):
    return bin(x & 0xFFFF).count('1')


def _addr_mode(P, W):
    if P == 0:
        return POST_INDEX, True            # post-index always writes back
    return (OFFSET, False) if W == 0 else (PRE_INDEX, True)


def decode_a32(word, addr=0, offset=0):
    """Decode one A32 word into a DecodedWord with memory effects derived purely from encoding fields."""
    w = word & 0xFFFFFFFF
    d = DecodedWord(offset=offset, addr=addr, word=w, isa='A32')
    cond = (w >> 28) & 0xF
    op1 = (w >> 25) & 0x7       # bits 27:25
    d.conditional = cond != AL
    conditional = cond != AL

    # ---- op1 == 0b010 / 0b011 : single data transfer (LDR/STR/LDRB/STRB) ----
    if op1 in (0b010, 0b011):
        if op1 == 0b011 and (w >> 4) & 1:
            # media instructions (bit25=1 & bit4=1): not simple load/store. Some are memory (e.g. none common);
            # mark recognized-non-memory unless it is an undefined pattern.
            d.form = 'MEDIA'
            return d
        I = (w >> 25) & 1
        P = (w >> 24) & 1
        U = (w >> 23) & 1
        B = (w >> 22) & 1
        W = (w >> 21) & 1
        L = (w >> 20) & 1
        Rn = (w >> 16) & 0xF
        Rt = (w >> 12) & 0xF
        width = 1 if B else 4
        mode, wb = _addr_mode(P, W)
        if cond == 0xF:
            # PLD/PLI/unpredictable in this space: memory prefetch hint (read), never a register/candidate write
            d.is_memory = True
            d.form = 'PLD_or_unpredictable'
            d.unknown_mem_semantics = True
            e = MemEffect(kind=READ, width=width, addr_mode=mode, base_kind=(BASE_PC if Rn == PC else BASE_REG),
                          base_reg=Rn, writeback=False, conditional=False, cond_code=cond,
                          note='unconditional LDR/STR space = PLD/PLI hint or UNPREDICTABLE')
            d.effects.append(e)
            return d
        d.is_memory = True
        kind = READ if L else WRITE
        base_kind = BASE_PC if Rn == PC else (BASE_SP if Rn == SP else BASE_REG)
        if Rn == PC and I == 0:
            mode = LITERAL
        e = MemEffect(kind=kind, width=width, addr_mode=mode, base_kind=base_kind, base_reg=Rn,
                      index_reg=(w & 0xF) if I else None,
                      imm_offset=((U and 1 or -1) * (w & 0xFFF)) if not I else None,
                      writeback=wb, conditional=conditional, cond_code=cond)
        d.form = ('LDR' if L else 'STR') + ('B' if B else '') + ('_reg' if I else '_imm')
        d.effects.append(e)
        return d

    # ---- op1 == 0b100 : block data transfer (LDM/STM/PUSH/POP) ----
    if op1 == 0b100:
        P = (w >> 24) & 1
        U = (w >> 23) & 1
        S = (w >> 22) & 1
        W = (w >> 21) & 1
        L = (w >> 20) & 1
        Rn = (w >> 16) & 0xF
        reglist = w & 0xFFFF
        count = _popcount(reglist)
        if cond == 0xF:
            d.form = 'UNDEF_block_cond1111'
            d.undecodable = True
            return d
        d.is_memory = True
        kind = READ if L else WRITE
        is_push = (not L) and P == 1 and U == 0 and W == 1 and Rn == SP
        is_pop = L and P == 0 and U == 1 and W == 1 and Rn == SP
        d.form = 'POP' if is_pop else ('PUSH' if is_push else ('LDM' if L else 'STM'))
        e = MemEffect(kind=kind, width=4, transfer_count=max(count, 1), addr_mode=BLOCK,
                      base_kind=(BASE_SP if Rn == SP else BASE_REG), base_reg=Rn,
                      writeback=bool(W), conditional=conditional, cond_code=cond, multi_address=count > 1,
                      note=f'register_list=0x{reglist:04x} count={count} P={P} U={U}')
        if count == 0:
            d.unknown_mem_semantics = True
            e.note += ' EMPTY_LIST_unpredictable'
        d.effects.append(e)
        return d

    # ---- op1 == 0b000 : extra load/store, synchronization, else data-processing ----
    if op1 == 0b000:
        bit7 = (w >> 7) & 1
        bit4 = (w >> 4) & 1
        if bit7 and bit4:
            op2 = (w >> 5) & 0x3   # sh
            if op2 == 0:
                # multiply / synchronization (bits[7:4]==1001, bits[27:24]==0b0001)
                if ((w >> 24) & 0xF) == 0b0001 and ((w >> 4) & 0xF) == 0b1001:
                    # synchronization: SWP/SWPB (bit23=0) or LDREX/STREX family (bit23=1)
                    Rn = (w >> 16) & 0xF
                    d.is_memory = True
                    if (w >> 23) & 1 == 0:
                        # SWP/SWPB (bit22 = B)
                        B = (w >> 22) & 1
                        d.form = 'SWPB' if B else 'SWP'
                        d.effects.append(MemEffect(kind=RMW, width=1 if B else 4, addr_mode=OFFSET,
                                                   base_reg=Rn, conditional=conditional, cond_code=cond,
                                                   note='SWP: atomic read+write (deprecated)'))
                        return d
                    # LDREX/STREX family: bit20 L; size from bits[22:21]
                    L = (w >> 20) & 1
                    sz = (w >> 21) & 0x3   # 00=word,01=D(8),10=B(1),11=H(2)
                    wid = {0: 4, 1: 8, 2: 1, 3: 2}[sz]
                    if L:
                        d.form = {0: 'LDREX', 1: 'LDREXD', 2: 'LDREXB', 3: 'LDREXH'}[sz]
                        d.effects.append(MemEffect(kind=READ, width=wid, transfer_count=1, addr_mode=OFFSET,
                                                   base_reg=Rn, conditional=conditional, cond_code=cond))
                    else:
                        d.form = {0: 'STREX', 1: 'STREXD', 2: 'STREXB', 3: 'STREXH'}[sz]
                        d.effects.append(MemEffect(kind=WRITE, width=wid, transfer_count=1, addr_mode=OFFSET,
                                                   base_reg=Rn, conditional=conditional, cond_code=cond,
                                                   store_conditional=True,
                                                   note='STREX: write happens only if exclusive monitor holds'))
                    return d
                d.form = 'MUL'   # multiply, not memory
                return d
            # extra load/store (op2 in 1,2,3)
            P = (w >> 24) & 1
            U = (w >> 23) & 1
            imm_form = (w >> 22) & 1
            W = (w >> 21) & 1
            L = (w >> 20) & 1
            Rn = (w >> 16) & 0xF
            mode, wb = _addr_mode(P, W)
            d.is_memory = True
            base_kind = BASE_PC if Rn == PC else (BASE_SP if Rn == SP else BASE_REG)
            imm = (((w >> 8) & 0xF) << 4) | (w & 0xF)
            common = dict(addr_mode=mode, base_kind=base_kind, base_reg=Rn,
                          index_reg=None if imm_form else (w & 0xF),
                          imm_offset=((1 if U else -1) * imm) if imm_form else None,
                          writeback=wb, conditional=conditional, cond_code=cond)
            if op2 == 0b01:
                d.form = 'LDRH' if L else 'STRH'
                d.effects.append(MemEffect(kind=READ if L else WRITE, width=2, **common))
            elif op2 == 0b10:
                if L:
                    d.form = 'LDRSB'
                    d.effects.append(MemEffect(kind=READ, width=1, **common))
                else:
                    d.form = 'LDRD'
                    d.effects.append(MemEffect(kind=READ, width=8, transfer_count=1, multi_address=True, **common))
            else:  # op2 == 0b11
                if L:
                    d.form = 'LDRSH'
                    d.effects.append(MemEffect(kind=READ, width=2, **common))
                else:
                    d.form = 'STRD'
                    d.effects.append(MemEffect(kind=WRITE, width=8, transfer_count=1, multi_address=True, **common))
            return d
        d.form = 'DP'   # data-processing register, not memory
        return d

    # ---- op1 == 0b001 : data-processing immediate (MOVW/MOVT/etc) : not memory ----
    if op1 == 0b001:
        d.form = 'DP_imm'
        return d

    # ---- op1 == 0b101 : branch / BLX-imm (interworking) ----
    if op1 == 0b101:
        d.form = 'BLX_imm' if cond == 0xF else ('BL' if (w >> 24) & 1 else 'B')
        return d

    # ---- op1 == 0b110 : coprocessor / VFP load-store (LDC/STC/VLDR/VSTR/VLDM/VSTM) ----
    if op1 == 0b110:
        L = (w >> 20) & 1
        Rn = (w >> 16) & 0xF
        coproc = (w >> 8) & 0xF
        P = (w >> 24) & 1
        W = (w >> 21) & 1
        d.is_memory = True
        is_vfp = coproc in (10, 11)
        d.form = ('VLDR_or_VLDM' if L else 'VSTR_or_VSTM') if is_vfp else ('LDC' if L else 'STC')
        # footprint: VFP single=4 (coproc10) / double=8 (coproc11); multi (VLDM/VSTM) count in imm8. Conservative.
        imm8 = w & 0xFF
        elem = 8 if coproc == 11 else 4
        count = max(imm8 // (elem // 4), 1) if imm8 else 1
        e = MemEffect(kind=READ if L else WRITE, width=elem, transfer_count=count, addr_mode=BLOCK,
                      base_kind=(BASE_PC if Rn == PC else BASE_REG), base_reg=Rn,
                      writeback=bool(W), conditional=conditional, cond_code=cond, multi_address=count > 1,
                      note=f'coprocessor {coproc} load/store; footprint conservative')
        if not is_vfp:
            d.unknown_mem_semantics = True
            e.note += ' generic-coprocessor footprint UNKNOWN'
        d.effects.append(e)
        return d

    # ---- op1 == 0b111 : coprocessor data ops / SVC / Advanced SIMD ----
    if op1 == 0b111:
        if (w >> 24) & 1:
            d.form = 'SVC'       # supervisor call, not memory
            return d
        d.form = 'CDP_or_MCR_MRC'   # coprocessor register ops; MCR/MRC are register<->coproc, not memory
        return d

    d.undecodable = True
    return d


# -------- Thumb subset (SYNTHETIC COVERAGE unless ISA evidence shows Thumb in firmware) --------

def decode_t16(half, addr=0, offset=0):
    """Decode one 16-bit Thumb instruction's memory effect (subset for synthetic coverage)."""
    h = half & 0xFFFF
    d = DecodedWord(offset=offset, addr=addr, word=h, isa='T16')
    top5 = (h >> 11) & 0x1F
    top6 = (h >> 10) & 0x3F
    # LDR/STR immediate (word) 0b0110x, byte 0b0111x, halfword 0b1000x
    if (h >> 13) & 0x7 == 0b011:
        B = (h >> 12) & 1
        L = (h >> 11) & 1
        d.is_memory = True
        d.form = ('LDR' if L else 'STR') + ('B' if B else '') + '_imm_T16'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=1 if B else 4,
                                   addr_mode=OFFSET, base_reg=(h >> 3) & 0x7))
        return d
    if top5 == 0b10001 or top5 == 0b10000:  # LDRH/STRH imm
        L = (h >> 11) & 1
        d.is_memory = True
        d.form = ('LDRH' if L else 'STRH') + '_imm_T16'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=2, addr_mode=OFFSET, base_reg=(h >> 3) & 0x7))
        return d
    if top5 == 0b01001:  # LDR literal (PC-relative)
        d.is_memory = True
        d.form = 'LDR_literal_T16'
        d.effects.append(MemEffect(kind=READ, width=4, addr_mode=LITERAL, base_kind=BASE_PC, base_reg=PC))
        return d
    if top5 == 0b10011 or top5 == 0b10010:  # LDR/STR SP-relative
        L = (h >> 11) & 1
        d.is_memory = True
        d.form = ('LDR' if L else 'STR') + '_sp_T16'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=4, addr_mode=OFFSET, base_kind=BASE_SP, base_reg=SP))
        return d
    if top6 == 0b010100 or top6 == 0b010101:  # LDR/STR register offset (0b0101 xxx)
        d.is_memory = True
        L = (h >> 11) & 1
        d.form = 'LDRSTR_reg_T16'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=4, addr_mode=OFFSET, base_reg=(h >> 3) & 0x7,
                                   index_reg=(h >> 6) & 0x7))
        return d
    if (h >> 9) & 0x7F == 0b1011010:  # PUSH
        count = _popcount(h & 0x1FF)
        d.is_memory = True
        d.form = 'PUSH_T16'
        d.effects.append(MemEffect(kind=WRITE, width=4, transfer_count=max(count, 1), addr_mode=BLOCK,
                                   base_kind=BASE_SP, base_reg=SP, writeback=True, multi_address=count > 1))
        return d
    if (h >> 9) & 0x7F == 0b1011110:  # POP
        count = _popcount(h & 0x1FF)
        d.is_memory = True
        d.form = 'POP_T16'
        d.effects.append(MemEffect(kind=READ, width=4, transfer_count=max(count, 1), addr_mode=BLOCK,
                                   base_kind=BASE_SP, base_reg=SP, writeback=True, multi_address=count > 1))
        return d
    if top5 == 0b11000 or top5 == 0b11001:  # STMIA/LDMIA
        L = (h >> 11) & 1
        count = _popcount(h & 0xFF)
        d.is_memory = True
        d.form = ('LDMIA' if L else 'STMIA') + '_T16'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=4, transfer_count=max(count, 1),
                                   addr_mode=BLOCK, base_reg=(h >> 8) & 0x7, writeback=True, multi_address=count > 1))
        return d
    d.form = 'T16_nonmem_or_unknown'
    return d


def is_t32_prefix(half):
    """A 16-bit half is the first half of a 32-bit Thumb-2 instruction when its top 5 bits are 0b11101/11110/11111."""
    return (half >> 11) & 0x1F in (0b11101, 0b11110, 0b11111)


def decode_t32(w, addr=0, offset=0):
    """Decode a 32-bit Thumb-2 word (halfwords packed hi<<16|lo). Memory subset for synthetic coverage."""
    d = DecodedWord(offset=offset, addr=addr, word=w & 0xFFFFFFFF, isa='T32')
    hw1 = (w >> 16) & 0xFFFF
    hw2 = w & 0xFFFF
    op1 = (hw1 >> 9) & 0x3   # bits [10:9] of hw1 within 0b11101 class... use the load/store group test
    # Load/store single: hw1 top bits 0b11111000 .... (0xF8xx) family
    if (hw1 & 0xFE40) == 0xE840:   # LDRD/STRD/ tbb etc (0b1110100xx1x0) - dual
        L = (hw1 >> 4) & 1
        d.is_memory = True
        d.form = ('LDRD' if L else 'STRD') + '_T32'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=8, transfer_count=1, multi_address=True,
                                   base_reg=(hw1 & 0xF)))
        return d
    if (hw1 & 0xFF10) == 0xE810 or (hw1 & 0xFF10) == 0xE900:  # LDM/STM T32
        L = (hw1 >> 4) & 1
        count = _popcount(hw2)
        d.is_memory = True
        d.form = ('LDM' if L else 'STM') + '_T32'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=4, transfer_count=max(count, 1),
                                   addr_mode=BLOCK, base_reg=(hw1 & 0xF), multi_address=count > 1))
        return d
    if (hw1 & 0xFE00) == 0xF800:   # single LDR/STR T32 (0b11111000....)
        L = (hw1 >> 4) & 1
        sz = (hw1 >> 5) & 0x3      # 00=byte,01=half,10=word
        width = {0: 1, 1: 2, 2: 4, 3: 4}[sz]
        Rn = hw1 & 0xF
        d.is_memory = True
        d.form = ('LDR' if L else 'STR') + '_T32'
        d.effects.append(MemEffect(kind=READ if L else WRITE, width=width, addr_mode=OFFSET,
                                   base_kind=BASE_PC if Rn == PC else BASE_REG, base_reg=Rn))
        return d
    d.form = 'T32_nonmem_or_unknown'
    return d
