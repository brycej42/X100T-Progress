# SPDX-License-Identifier: GPL-2.0-or-later
"""M20 memory-effect record schema (Gate C/D).

A memory EFFECT is one architectural access footprint. An instruction may yield zero, one, or several
effects. The oracle (arm_memory_oracle) fills these records from encoding fields only.

Footprint convention: an effect covers bytes [addr_lo, addr_hi] inclusive at a *known* base, OR, when the
base is unknown, the width/count still describe the footprint SIZE for the abstract-interpretation stage.
Multi-register block transfers (LDM/STM/PUSH/POP) are represented as ONE conservative contiguous range
effect of count*4 bytes (transfer_count recorded); this is the documented M20 representation (Gate D).
"""
from dataclasses import dataclass, field, asdict
from typing import Optional

# effect kinds
READ = 'read'
WRITE = 'write'
RMW = 'read_modify_write'

# addressing modes
OFFSET = 'offset'
PRE_INDEX = 'pre_index'
POST_INDEX = 'post_index'
LITERAL = 'pc_relative_literal'
BLOCK = 'block'              # LDM/STM/PUSH/POP contiguous footprint
NONE_ADDR = 'none'

# base provenance kinds (filled by the encoding, refined by abstract interp later)
BASE_REG = 'base_register'
BASE_PC = 'base_pc'
BASE_SP = 'base_sp'


@dataclass
class MemEffect:
    """One architectural memory effect decoded from an instruction word."""
    kind: str                      # READ | WRITE | RMW
    width: int                     # bytes PER element (1,2,4,8); for BLOCK this is 4
    transfer_count: int = 1        # number of elements (BLOCK: register count; LDRD/STRD: 2 words -> width 8, count 1)
    addr_mode: str = OFFSET
    base_kind: str = BASE_REG      # BASE_REG | BASE_PC | BASE_SP
    base_reg: Optional[int] = None # ARM register number of the base
    index_reg: Optional[int] = None
    imm_offset: Optional[int] = None   # signed immediate offset when applicable
    shift_amount: int = 0
    writeback: bool = False
    conditional: bool = False      # cond != AL (0b1110)
    cond_code: int = 0xE
    store_conditional: bool = False  # STREX: the write may not happen (conditional on monitor)
    multi_address: bool = False    # block transfer / dual: touches more than one address
    can_wrap: bool = True          # effective address arithmetic is modulo 2^32
    mmio_possible: bool = False    # base provenance may be an MMIO region (set later)
    note: str = ''

    def footprint_bytes(self) -> int:
        """Total contiguous byte footprint the effect may touch (conservative)."""
        if self.addr_mode == BLOCK:
            return self.width * self.transfer_count
        return self.width * self.transfer_count


@dataclass
class DecodedWord:
    """The oracle's verdict for one 4-byte word, independent of Capstone."""
    offset: int                    # byte offset within region
    addr: int                      # virtual address
    word: int                      # raw little-endian 32-bit value
    isa: str = 'A32'               # A32 | T32 | T16 | UNKNOWN
    is_memory: bool = False
    undecodable: bool = False      # encoding not recognized at all
    unknown_mem_semantics: bool = False  # recognized class but memory footprint cannot be bounded
    form: str = ''                 # human-readable encoding class, e.g. 'LDR_imm', 'LDM', 'VLDR'
    effects: list = field(default_factory=list)   # list[MemEffect]

    def to_json(self):
        d = dict(offset=self.offset, addr=hex(self.addr), word=f'{self.word:#010x}', isa=self.isa,
                 is_memory=self.is_memory, undecodable=self.undecodable,
                 unknown_mem_semantics=self.unknown_mem_semantics, form=self.form,
                 effects=[asdict(e) for e in self.effects])
        return d
