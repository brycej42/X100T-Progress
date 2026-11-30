# SPDX-License-Identifier: GPL-2.0-or-later
"""Static checks of the Clang-built adapter: instruction set, relocations, reach, undefined names."""
import json
import struct

import capstone
import pytest
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

from x100t_dev import film_processing_mod as mod

ALLOWED_RELOCATIONS = {'R_ARM_CALL', 'R_ARM_JUMP24', 'R_ARM_MOVW_ABS_NC', 'R_ARM_MOVT_ABS'}
FORBIDDEN = ('vmov', 'vldr', 'vstr', 'vadd', 'vmul', 'fmxr', 'fmrx', 'svc', 'bkpt', 'udf', 'wfi', 'wfe', 'mcr', 'mrc',
             'ldrex', 'strex', 'dmb', 'dsb', 'isb', 'blx', 'ldrd', 'strd')


@pytest.fixture(scope='module')
def elf():
    stream = (mod.BUILD / 'film-processing.elf').open('rb')
    yield ELFFile(stream)
    stream.close()


def text(elf):
    section = elf.get_section_by_name('.text')
    return section['sh_addr'], section.data()


def test_elf_is_static_soft_float_arm(elf):
    assert elf['e_machine'] == 'EM_ARM' and elf.elfclass == 32 and elf.little_endian
    assert elf['e_flags'] & 0xff000000 == 0x05000000
    assert elf['e_flags'] & 0x400 == 0, 'hard-float ABI flag'
    assert elf.get_section_by_name('.dynamic') is None and elf.get_section_by_name('.got') is None


def test_every_relocation_is_absolute_or_a_direct_arm_branch(elf):
    seen = set()
    for section in elf.iter_sections():
        if isinstance(section, RelocationSection):
            for relocation in section.iter_relocations():
                seen.add(capstone_name(relocation['r_info_type']))
    assert seen <= ALLOWED_RELOCATIONS


def capstone_name(value):
    return {28: 'R_ARM_CALL', 29: 'R_ARM_JUMP24', 43: 'R_ARM_MOVW_ABS_NC', 44: 'R_ARM_MOVT_ABS'}.get(value, str(value))


def test_only_named_stock_routines_are_undefined():
    from pathlib import Path
    objects = [mod.BUILD / name for name in ('x100t_film_processing.o', 'recipes.gen.o', 'thunks.o')]
    names = set()
    for path in objects:
        names |= {line.split()[-1] for line in mod.run(mod.LLVM / 'llvm-nm.exe', '-u', path).splitlines() if line.strip()}
    local = {'film_recipes', 'film_chroma_lookup', 'film_matrix_lookup'}
    assert names - local == set(mod.CALLEES)


def test_instructions_are_plain_arm_with_no_system_or_float_use(elf):
    base, data = text(elf)
    disassembler = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    rows = list(disassembler.disasm(data, base))
    assert len(rows) * 4 == len(data), 'every word decodes as ARM'
    assert not [row.mnemonic for row in rows if row.mnemonic.startswith(FORBIDDEN)]


def test_branches_stay_in_text_or_reach_located_stock(elf):
    base, data = text(elf)
    stock = set(mod.stock_addresses().values())
    for at in range(0, len(data), 4):
        word = struct.unpack_from('<I', data, at)[0]
        if word & 0x0e000000 == 0x0a000000:
            delta = (word & 0xffffff) << 2
            delta -= (1 << 26) if delta & (1 << 25) else 0
            target = base + at + 8 + delta
            assert base <= target < base + len(data) or target in stock, hex(base + at)


def test_hook_words_reach_their_targets():
    manifest = json.loads((mod.BUILD / 'manifest.json').read_text())
    for _, site, target in mod.sites():
        word = mod.branch(site, int(manifest['symbols'][target], 0))
        assert word >> 24 == 0xeb


def test_no_writable_data_outside_the_state_block(elf):
    assert elf.get_section_by_name('.bss') is None or elf.get_section_by_name('.bss')['sh_size'] == 0
    data = elf.get_section_by_name('.data')
    assert data is None or data['sh_size'] == 0


def test_manifest_says_it_is_not_installable():
    manifest = json.loads((mod.BUILD / 'manifest.json').read_text())
    assert manifest['status'].startswith('EMULATED RAM ONLY')
    assert not list(mod.BUILD.glob('*.DAT')) and not list(mod.BUILD.glob('ff*'))
