# SPDX-License-Identifier: GPL-2.0-or-later
"""The mod's memory layout (M51, X100T_M51_MEMORY_BUDGET.md, X100T_M51_MOD_ARCHITECTURE.md): every allocation the
emulator install makes in the candidate region 0x4d0000-0x600000, with owner, lifetime and class, and the checks that
make an oversized or overlapping layout fail at build and install time instead of overwriting a neighbour.

A passing check means the allocations fit the declared regions and do not overlap each other. It says nothing about
whether the firmware itself uses these addresses: every region here is CANDIDATE (emulator-tested, physically
unverified). NO SAFE REGION VERIFIED.

Usage: python -m x100t_dev.memory_layout ELF [--adapter-bytes N] [--menu-end ADDRESS] [--json OUT]"""
import argparse
import json
import subprocess
from pathlib import Path

CANDIDATE = 'candidate: emulator-tested, physically unverified'
# The regions, in address order. Each allocator owns one; its end is the next region's start.
REGIONS = (
    dict(name='film adapter', start=0x4d0000, end=0x510000, owner='film_processing_mod.py (adapter build, card film tables)',
         lifetime='boot to power-off'),
    dict(name='menu data', start=0x510000, end=0x5a0000, owner='film_menu.py / fx_menu.py (menu.place: nodes, records, texts, icons)',
         lifetime='boot to power-off'),
    dict(name='mod image', start=0x5a0000, end=0x5f0000, owner='still_effects.build (code, constants, zero-initialized state)',
         lifetime='boot to power-off'),
    dict(name='mod state', start=0x5f0000, end=0x600000, owner='still_effects.install (STATE blocks below)', lifetime='boot to power-off'),
)
MOD_IMAGE, STATE = 0x5a0000, 0x5f0000
# M51 experiment only (X100T_M51_ADDITIONAL_REGION.md): upstream's X100T 1.11 "cache-pre-text" spill claim
# (<private rev>), untouched in the M51 watches. Used only when X100T_FX_SPILL=1, for zero-initialized still-pass state.
SPILL = dict(name='spill experiment', start=0x2488000, end=0x2568000,
             owner='still_effects.build with X100T_FX_SPILL=1 (.spill: grain and still-pass tables, NOLOAD)',
             lifetime='boot to power-off', status='emulator experiment only: upstream claim, untouched in M51 watches; hardware UNKNOWN')
SPILL_SECTION = '.spill'
# M57 (X100T_M57_MEMORY_OPTIMIZATION.md): zero-initialized state the image does not carry, linked NOLOAD into the mod
# state region above its STATE blocks; the installer zeroes it. Inside the mod's own candidate region, so no new memory.
STATE_BSS_SECTION = '.state_bss'
STATE_BSS = dict(start=0x5f3000, end=0x600000)
# STATE blocks: (offset, bytes, name, owner, lifetime). Written by still_effects.install; read by the mod and the host.
STATE_BLOCKS = (
    (0x000, 0x200, 'x100t_fx (settings words)', 'still pass', 'boot'),
    (0x400, 0x100, 'x100t_fx_words (shift words)', 'settings', 'boot'),
    (0x540, 0x040, 'x100t_fx_store (card store state)', 'settings', 'boot'),
    (0x600, 0x204, 'x100t_fx_reports (commit log)', 'menu commit', 'boot'),
    (0xa00, 0x014, 'x100t_fx_menu_state', 'menu', 'boot'),
    (0xa20, 0x020, 'x100t_fx_profile_counts', 'profiles', 'boot'),
    (0xac0, 0x004, 'x100t_fx_tile_pending', 'status tile', 'boot'),
    (0xae0, 0x020, 'x100t_fx_tab_column', 'menu', 'boot'),
    (0xb40, 0x010, 'x100t_fx_clarity_state', 'clarity', 'boot'),
    (0xb60, 0x080, 'x100t_fx_reset', 'FILM EFFECTS RESET', 'boot'),
    (0xc00, 0x200, 'x100t_fx_file (settings file image)', 'settings', 'boot'),
    (0xe80, 0x020, 'x100t_fx_recipe_status', 'recipes', 'boot'),
    (0xea0, 0x040, 'x100t_fx_readback', 'settings (tests)', 'boot'),
    (0x1000, 0x400, 'x100t_fx_card_plan', 'card films', 'boot'),
    (0x1400, 0x100, 'x100t_fx_update (M64 UPDATE RECIPE)', 'recipe management', 'boot'),
    (0x1500, 0x080, 'x100t_fx_pages (M65: sixteen groups, sixteen titles; M57-M64 at 0xb00)', 'menu', 'boot'),
    (0x1580, 0x200, 'x100t_fx_row_icons (M65: 64 pairs; M49-M64 16 at 0x980)', 'menu', 'boot'),
    (0x1780, 0x020, 'x100t_fx_mono_rows (M65 MONOCHROMATIC COLOR availability)', 'menu', 'boot'),
    (0x17a0, 0x060, 'x100t_fx_raw (M65 RAW CONVERSION added films and report)', 'RAW CONVERSION', 'boot'),
    (0x1800, 0x200, 'x100t_fx_select (M67 UNSELECT RECIPE, COMPARE WITH CURRENT)', 'recipe management', 'boot'),
    (0x1a00, 0x100, 'x100t_fx_text (M76 RENAME RECIPE text entry)', 'recipe management', 'boot'),
    # M87 (src/x100t_dev/shooting_menu.py): written and read only in a build with the option that uses them
    (0x1b00, 0x100, 'x100t_names_text (M87 CUSTOM SETTING NAMES text entry)', 'custom setting names', 'boot'),
    (0x1c00, 0x0c0, 'x100t_extra_rows (M87 rows after NAME RECIPE)', 'menu', 'boot'),
    (0x1d00, 0x080, 'x100t_slot_plan (M87 C1-C7 labels)', 'menu', 'boot'),
    (0x1d80, 0x010, 'x100t_roll_plan (M87 FILM ROLL row label)', 'film roll', 'boot'),
    (0x2000, 0x020, 'x100t_fx_recipe_result', 'recipes', 'boot'),
    (0x2020, 0x020, 'x100t_fx_diagnostics', 'settings (tests)', 'boot'),
    (0x2040, 0x024, 'x100t_fx_auto_readback', 'settings (tests)', 'boot'),
    (0x2200, 0x100, 'x100t_fx_directory (card film listing)', 'card films', 'boot'),
    (0x2300, 0x100, 'x100t_fx_tile_icons', 'status tile', 'boot'),
    (0x2400, 0x170, 'x100t_fx_recipes (C1-C7 recipes; M57: 7 x 48 bytes; M64: 7 x 50; M72: 7 x 52 = 0x16c)', 'recipes', 'boot'),
    (0x2600, 0x040, 'x100t_fx_library (report)', 'recipe library', 'boot'),
    (0x2640, 0x160, 'x100t_fx_library_plan', 'recipe library', 'boot'),
    (0x27c0, 0x200, 'x100t_fx_actions (save, favorites)', 'recipe management', 'boot'),
    (0x2a00, 0x200, 'x100t_fx_manage (duplicate, delete)', 'recipe management', 'boot'),
    (0x2c00, 0x080, 'x100t_fx_values (live effects; M57: 17 of 32 words, moved from +0x500; M64: 20)', 'settings', 'boot'),
    (0x2c80, 0x020, 'x100t_fx_stamp (DATE STAMP report)', 'still pass', 'boot'),
    (0x2ca0, 0x020, 'x100t_fx_quality (M58 ULTRAFINE mode and report)', 'still pass', 'boot'),
    (0x2cc0, 0x040, 'x100t_fx_options (M87 shooting options, value words 48-63)', 'settings', 'boot'),
)
LLVM = Path(__file__).resolve().parents[2] / 'llvm-mingw-20261020-ucrt-x86_64/bin'


class LayoutError(ValueError):
    pass


def check_state_blocks(blocks=STATE_BLOCKS, limit=REGIONS[3]['end'] - STATE):
    """STATE blocks lie inside the mod state region and do not overlap one another."""
    ordered = sorted(blocks)
    for (a, n, name, *_), (b, _, other, *_) in zip(ordered, ordered[1:]):
        if a + n > b:
            raise LayoutError(f'STATE blocks overlap: {name} (+{a:#x}, {n:#x} bytes) and {other} (+{b:#x})')
    last = ordered[-1]
    if last[0] + last[1] > limit:
        raise LayoutError(f'STATE block {last[2]} ends past the mod state region')
    return ordered[-1][0] + ordered[-1][1]


def sections(elf):
    """(name, address, size, alignment, flags) of the ELF's allocated sections, from llvm-readelf."""
    out = subprocess.run([str(LLVM / 'llvm-readelf.exe'), '-S', '-W', str(elf)], check=True, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        parts = line.replace('[ ', '[').split()
        if len(parts) >= 10 and parts[0].startswith('[') and parts[1].startswith('.') and 'A' in parts[7]:
            rows.append((parts[1], int(parts[3], 16), int(parts[5], 16), int(parts[-1]), parts[7]))
    return rows


def symbols(elf):
    """(name, address, size, kind) of sized symbols, from llvm-nm."""
    out = subprocess.run([str(LLVM / 'llvm-nm.exe'), '-S', '--size-sort', str(elf)], check=True, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 4:
            rows.append((parts[3], int(parts[0], 16), int(parts[1], 16), parts[2]))
    return rows


def object_sizes(objects):
    """Per object file: text (code and constants), data and bss bytes, from llvm-size."""
    out = {}
    for path in objects:
        text = subprocess.run([str(LLVM / 'llvm-size.exe'), '-A', str(path)], check=True, capture_output=True, text=True).stdout
        sizes = dict(text=0, data=0, bss=0)
        for line in text.splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0].startswith('.') and parts[1].isdigit():
                kind = 'bss' if parts[0].startswith('.bss') else 'data' if parts[0].startswith('.data') else \
                    'text' if parts[0].startswith(('.text', '.rodata')) else None
                if kind:
                    sizes[kind] += int(parts[1])
        out[Path(path).name] = sizes
    return out


def image_layout(elf, objects=(), image_bytes=None):
    """The mod image's sections and its largest symbols; fails when it would pass STATE or its sections overlap."""
    every = sections(elf)
    spill = [s for s in every if s[0] == SPILL_SECTION]
    state_bss = [s for s in every if s[0] == STATE_BSS_SECTION]
    secs = [s for s in every if s[0] not in (SPILL_SECTION, STATE_BSS_SECTION)]
    blocks_end = STATE + check_state_blocks()
    for name, address, size, _, flags in state_bss:
        if address < STATE_BSS['start'] or address < blocks_end or address + size > STATE_BSS['end']:
            raise LayoutError(f'{name} {address:#x}-{address + size:#x} leaves {STATE_BSS["start"]:#x}-{STATE_BSS["end"]:#x} '
                              f'or meets the STATE blocks (end {blocks_end:#x})')
    for name, address, size, _, _ in spill:
        if address < SPILL['start'] or address + size > SPILL['end']:
            raise LayoutError(f'{name} {address:#x}-{address + size:#x} leaves the spill experiment range')
    end = max(address + size for _, address, size, _, _ in secs)
    ordered = sorted(secs, key=lambda s: s[1])
    for a, b in zip(ordered, ordered[1:]):
        if a[1] + a[2] > b[1]:
            raise LayoutError(f'sections overlap: {a[0]} and {b[0]}')
    if ordered[0][1] < MOD_IMAGE or end > STATE:
        raise LayoutError(f'mod image {ordered[0][1]:#x}-{end:#x} leaves {MOD_IMAGE:#x}-{STATE:#x}')
    if image_bytes is not None and MOD_IMAGE + image_bytes > STATE:
        raise LayoutError('mod image file exceeds its region')
    syms = symbols(elf)
    return dict(start=MOD_IMAGE, end=end, limit=STATE, headroom=STATE - end, bytes=end - MOD_IMAGE,
                spill=[dict(name=n, start=hex(a), end=hex(a + sz), size=sz, align=al) for n, a, sz, al, _ in spill],
                state_bss=[dict(name=n, start=hex(a), end=hex(a + sz), size=sz, align=al) for n, a, sz, al, _ in state_bss],
                sections=[dict(name=n, start=hex(a), end=hex(a + s), size=s, align=al, flags=f) for n, a, s, al, f in ordered],
                largest=[dict(name=n, address=hex(a), size=s, kind=k) for n, a, s, k in sorted(syms, key=lambda r: -r[2])[:40]],
                objects=object_sizes(objects) if objects else {})


def full_layout(image, adapter_bytes=None, menu_end=None):
    """Every region with its use and headroom; fails on any overrun into the next region."""
    regions = []
    used = {'film adapter': adapter_bytes, 'menu data': None if menu_end is None else menu_end - REGIONS[1]['start'],
            'mod image': image['bytes'],
            'mod state': max([check_state_blocks()] + [int(p['end'], 16) - STATE for p in image.get('state_bss', [])])}
    for region in REGIONS:
        size = region['end'] - region['start']
        n = used[region['name']]
        if n is not None and n > size:
            raise LayoutError(f"{region['name']} uses {n:#x} bytes of {size:#x}")
        regions.append(dict(region, start=hex(region['start']), end=hex(region['end']), size=size, used=n,
                            headroom=None if n is None else size - n, status=CANDIDATE))
    for part in image.get('spill', []):
        regions.append(dict(SPILL, start=hex(SPILL['start']), end=hex(SPILL['end']), size=SPILL['end'] - SPILL['start'],
                            used=part['size'], headroom=SPILL['end'] - SPILL['start'] - part['size']))
    return dict(schema='x100t-memory-layout-1', regions=regions, image=image,
                state_blocks=[dict(offset=hex(o), size=n, name=name, owner=owner, lifetime=life)
                              for o, n, name, owner, life in STATE_BLOCKS],
                note='A passing layout check is not hardware evidence. NO SAFE REGION VERIFIED.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('elf', type=Path)
    parser.add_argument('--adapter-bytes', type=lambda v: int(v, 0))
    parser.add_argument('--menu-end', type=lambda v: int(v, 0))
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    objects = sorted(args.elf.parent.glob('*.o'))
    layout = full_layout(image_layout(args.elf, objects), args.adapter_bytes, args.menu_end)
    text = json.dumps(layout, indent=1)
    if args.json:
        args.json.write_text(text)
    for region in layout['regions']:
        print(region['name'], region['start'], region['end'], 'used', region['used'], 'headroom', region['headroom'])


if __name__ == '__main__':
    main()
