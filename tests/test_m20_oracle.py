# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 Gate C: synthetic regression for the independent encoding-level memory-effect oracle (HOST SYNTHETIC).

Every case asserts the oracle's classification of a KNOWN ARM encoding, derived from encoding fields only
(never Capstone's operand array). These are SYNTHETIC COVERAGE requirements - they do NOT assert the form
occurs in X100T firmware. Observation-in-firmware is reported separately by the ISA census. No camera."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports'))
sys.path.insert(0, str(DEV / 'src'))

from m20_tools import arm_memory_oracle as O
from m20_tools.memory_effect_schema import READ, WRITE, RMW, OFFSET, PRE_INDEX, POST_INDEX, LITERAL, BLOCK


def eff(w):
    d = O.decode_a32(w)
    return d, (d.effects[0] if d.effects else None)


# ---- ordinary offset LDR/STR, byte/halfword ----
def test_ldr_str_word_offset():
    d, e = eff(0xE5910004)  # ldr r0,[r1,#4]
    assert d.is_memory and e.kind == READ and e.width == 4 and e.addr_mode == OFFSET
    d, e = eff(0xE5810004)  # str r0,[r1,#4]
    assert e.kind == WRITE and e.width == 4

def test_byte_halfword():
    assert eff(0xE5D10004)[1].width == 1          # ldrb
    assert eff(0xE1D100B4)[1].width == 2          # ldrh r0,[r1,#4]
    assert eff(0xE1C100B4)[1].kind == WRITE        # strh

# ---- register-offset addressing ----
def test_register_offset():
    d, e = eff(0xE7910002)  # ldr r0,[r1,r2]
    assert e.index_reg == 2 and e.imm_offset is None

# ---- pre-index / post-index writeback ----
def test_pre_post_index():
    assert eff(0xE5B10004)[1].addr_mode == PRE_INDEX and eff(0xE5B10004)[1].writeback
    assert eff(0xE4910004)[1].addr_mode == POST_INDEX and eff(0xE4910004)[1].writeback

# ---- PC-relative literal ----
def test_pc_literal():
    d, e = eff(0xE59F0004)  # ldr r0,[pc,#4]
    assert e.addr_mode == LITERAL and e.base_kind == 'base_pc'

# ---- LDM / STM / PUSH / POP (M19 omits these) ----
def test_block_transfers():
    d, e = eff(0xE92D4010)  # push {r4,lr}
    assert d.form == 'PUSH' and e.kind == WRITE and e.transfer_count == 2 and e.addr_mode == BLOCK
    d, e = eff(0xE8BD8010)  # pop {r4,pc}
    assert d.form == 'POP' and e.kind == READ and e.transfer_count == 2
    d, e = eff(0xE8A00006)  # stmia r0!,{r1,r2}
    assert d.form == 'STM' and e.transfer_count == 2 and e.writeback
    d, e = eff(0xE890000E)  # ldmia r0,{r1,r2,r3}
    assert d.form == 'LDM' and e.transfer_count == 3 and e.multi_address

# ---- LDRD / STRD ----
def test_dual():
    assert eff(0xE1C100D8)[1].width == 8 and eff(0xE1C100D8)[0].form == 'LDRD'
    assert eff(0xE1C100F8)[0].form == 'STRD' and eff(0xE1C100F8)[1].kind == WRITE

# ---- LDREX / STREX (conditional store semantics) ----
def test_exclusive():
    d, e = eff(0xE1910F9F)  # ldrex r0,[r1]
    assert d.form == 'LDREX' and e.kind == READ and e.width == 4
    d, e = eff(0xE1820F91)  # strex r0,r1,[r2]
    assert d.form == 'STREX' and e.store_conditional and e.kind == WRITE

# ---- signed byte/halfword ----
def test_signed():
    assert eff(0xE1D100D4)[0].form == 'LDRSB' and eff(0xE1D100D4)[1].width == 1
    assert eff(0xE1D100F4)[0].form == 'LDRSH' and eff(0xE1D100F4)[1].width == 2

# ---- ARM conditional memory ----
def test_conditional_memory():
    d, e = eff(0x15910000)  # ldrne r0,[r1]
    assert e.conditional and e.cond_code == 0x1

# ---- VFP / coprocessor load (M19 omits these) ----
def test_vfp_coproc():
    d, e = eff(0xED910A00)  # vldr s0,[r1]
    assert d.is_memory and e.kind == READ
    d, e = eff(0xED010B00)  # vstr-ish double space / coproc store
    assert d.is_memory

# ---- SWP (deprecated RMW) ----
def test_swp():
    assert eff(0xE1012091)[1].kind == RMW

# ---- non-memory encodings must NOT be classified as memory ----
def test_nonmemory_not_memory():
    assert not eff(0xE0000291)[0].is_memory     # mul
    assert not eff(0xE3A00001)[0].is_memory     # mov r0,#1 (DP imm)
    assert not eff(0xE1A00001)[0].is_memory     # mov r0,r1 (DP reg)
    assert not eff(0xEB000000)[0].is_memory     # bl
    assert not eff(0xE1500001)[0].is_memory     # cmp r0,r1

# ---- Thumb 16-bit forms (SYNTHETIC COVERAGE) ----
def test_thumb16():
    assert O.decode_t16(0x6808).is_memory        # ldr r0,[r1,#0]
    assert O.decode_t16(0xB500).form == 'PUSH_T16'
    assert O.decode_t16(0xBD00).form == 'POP_T16'
    assert O.decode_t16(0x4800).form == 'LDR_literal_T16'

# ---- Thumb-2 32-bit forms (SYNTHETIC COVERAGE) ----
def test_thumb32():
    assert O.decode_t32(0xF8D10000).is_memory     # ldr.w r0,[r1]
    d = O.decode_t32(0xE8BD4010)                   # pop.w style LDM
    assert d.is_memory

# ---- ARM<->Thumb interworking marker ----
def test_interworking():
    assert O.decode_a32(0xFA000000).form == 'BLX_imm'   # blx label (cond=1111)

# ---- unknown / undecodable opcode accounting ----
def test_unknown_accounting():
    d = O.decode_a32(0xF7F0A000)   # UDF-like / unallocated in cond=1111 space
    # must be accounted: either recognized or marked undecodable/unknown - never silently 'memory, bounded'
    assert d.undecodable or (not d.is_memory) or d.unknown_mem_semantics

# ---- address wrap at 0xffffffff is representable (modular) ----
def test_wrap_flag():
    d, e = eff(0xE5910004)
    assert e.can_wrap is True

# ---- footprint accounting ----
def test_footprint():
    assert eff(0xE890000E)[1].footprint_bytes() == 12      # ldm 3 regs = 12 bytes
    assert eff(0xE1C100D8)[1].footprint_bytes() == 8       # ldrd = 8 bytes
    assert eff(0xE5910004)[1].footprint_bytes() == 4
