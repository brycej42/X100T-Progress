# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track B (X100T_M82_INTERWORKING_AUDIT.md, X100T_M82_THUMB2_OPTIMIZATION.md): the Thumb-2 build option's
guards. Host only: the installers' ARM-only symbol table, the entry functions kept ARM in source, the typed trampoline,
and a small link with this toolchain showing which absolute and assembly symbols a Thumb BL is turned into BLX for."""
import re
import subprocess

import pytest

from x100t_dev import still_effects as S

ENTRIES = ('x100t_fx_confirm_back', 'x100t_fx_confirm_ok', 'x100t_fx_page_screen_group', 'x100t_fx_page_value',
           'x100t_fx_reset_text', 'x100t_fx_row_grid', 'x100t_fx_row_value', 'x100t_fx_title_grid', 'x100t_fx_tree_item',
           'x100t_page_title_entry', 'x100t_tab_setup_entry', 'x100t_tab_shooting_entry', 'x100t_fx_slot_icon')


def test_arm_symbols_refuse_thumb_functions():
    table = S.ArmSymbols({'a': 0x5a0000, 'b': 0x5a0101}, {'b'})
    assert table['a'] == 0x5a0000
    with pytest.raises(ValueError, match='Thumb function'):
        table['b']
    assert dict(table)['b'] == 0x5a0101          # the raw table stays readable for reports


def test_thumb_files_are_limited_to_the_size_optimized_four():
    # M87 correction (2026-12-23, X100T_M87_COMPILER.md): -Oz for OZ_COLD_FILES is the default, so SIZE_OPTIMIZED holds them too. The
    # files that may be Thumb by default are still exactly these four, and no -Oz file overlaps them.
    four = frozenset(('x100t_fx_recipes.c', 'x100t_fx_directory.c', 'x100t_fx_settings.c', 'x100t_fx_profiles.c'))
    assert S.SIZE_OPTIMIZED - S.OZ_COLD_FILES == four and four <= S.SIZE_OPTIMIZED
    assert S.THUMB <= four


def test_stock_facing_entries_stay_arm_in_source():
    source = ''.join((S.DEV / 'mod' / f).read_text() for f in ('x100t_fx_settings.c', 'x100t_fx_recipes.c'))
    assert '#define X100T_ARM_ENTRY __attribute__((target("arm")))' in (S.DEV / 'mod/x100t_fx_settings.h').read_text()
    for name in ENTRIES:
        definitions = [m for m in re.finditer(r'^(.*\b%s\()' % name, source, re.M)
                       if not source[m.end():source.index('\n', m.end())].rstrip().endswith(';')]
        assert definitions and all(m.group(1).startswith('X100T_ARM_ENTRY ') for m in definitions), name


def test_trampoline_called_from_c_is_typed():
    entry = (S.DEV / 'mod/x100t_still_entry.S').read_text()
    assert '.global x100t_copy_original\n.type x100t_copy_original, %function\nx100t_copy_original:' in entry


def test_linker_interworks_only_typed_symbols(tmp_path):
    """The reason for arm_call_targets and the untyped-label refusal: a Thumb BL to a linker-script address or an
    untyped label stays BL (Thumb state into ARM code); to an ARM-typed absolute it becomes BLX."""
    (tmp_path / 't.c').write_text('void typed(void); void script(void); void label(void); volatile int after;\n'
                                  'void f(void){ typed(); script(); label(); after = 1; }\n')
    (tmp_path / 's.S').write_text('.arm\n.globl typed\n.type typed, %function\n.set typed, 0x99b910\n'
                                  '.globl label\nlabel:\n    bx lr\n')
    (tmp_path / 't.ld').write_text('SECTIONS { . = 0x5a0000; .text : { *(.text*) } }\nscript = 0x99b920;\n')
    run = lambda *a: subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True).stdout
    run(S.LLVM / 'clang.exe', '--target=armv7r-none-eabi', '-mcpu=cortex-r4', '-mthumb', '-O2', '-c', tmp_path / 't.c', '-o', tmp_path / 't.o')
    run(S.LLVM / 'clang.exe', '--target=armv7r-none-eabi', '-mcpu=cortex-r4', '-marm', '-c', tmp_path / 's.S', '-o', tmp_path / 's.o')
    run(S.DEV / 'arm-bin/arm-ld.exe', '-T', tmp_path / 't.ld', tmp_path / 't.o', tmp_path / 's.o', '-o', tmp_path / 't.elf')
    dis = run(S.LLVM / 'llvm-objdump.exe', '-d', '--triple=armv7r-none-eabi', tmp_path / 't.elf')
    symbols = run(S.LLVM / 'llvm-readelf.exe', '--symbols', '--wide', tmp_path / 't.elf')
    at = {f[7]: int(f[1], 16) for f in (l.split() for l in symbols.splitlines()) if len(f) >= 8 and f[7] in ('typed', 'script', 'label')}
    found = {int(m.group(2), 16): m.group(1) for m in re.finditer(r'\s(blx|bl)\s+0x([0-9a-f]+)', dis)}
    assert {name: found.get(address) for name, address in at.items()} == {'typed': 'blx', 'script': 'bl', 'label': 'bl'}
