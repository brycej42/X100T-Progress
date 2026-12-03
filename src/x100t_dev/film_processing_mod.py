# SPDX-License-Identifier: GPL-2.0-or-later
"""Build the X100T film processing adapter and place it in emulated RAM.

Outputs stay in reports/film-processing/build. There is no firmware image, unit
binary, loader or card file: install() writes the region and twelve verified BL words
into a running emulated board.
"""
import hashlib
import os
import json
import re
import struct
import subprocess
from pathlib import Path

from .hook_verify import HOOKS, symbols
from . import acros_recipes, film_transfer
from .stock_image import ROOT

DEV = ROOT / '.tools/x100t-dev'
SOURCE = DEV / 'mod'
BUILD = DEV / 'reports/film-processing/build'
# The default build holds sixteen card films; a capacity experiment builds its own adapter, so the default build is never
# overwritten (film_assets.CARD_COUNT).
from .film_assets import CARD_COUNT
CARD_DEFINES = (f'FILM_CARDS={CARD_COUNT}',)
if CARD_COUNT != 16:
    BUILD = BUILD.parent / f'build-cards{CARD_COUNT}'
GENERATED = DEV / 'reports/film-processing/generated/film-provenance.json'
LLVM = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
THUNKS = ROOT / 'decomp/mods/lib/films/thunks.S'
REGION = 0x4d0000
REGION_LIMIT = 0x600000
FLAGS = ['--target=armv7a-none-eabi', '-marm', '-march=armv7-a', '-mfloat-abi=soft', '-O1', '-std=gnu11',
         '-ffreestanding', '-fno-pic', '-fno-common', '-fno-builtin', '-fno-stack-protector',
         '-fno-omit-frame-pointer', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables',
         '-mno-unaligned-access', '-ffunction-sections', '-fdata-sections', '-Wall', '-Werror']
# Link names for stock callees; hook_verify.py checks each address.
CALLEES = {
    'scan_translate_option_group': 'scan_translate_option_group',
    'scan_translate_kind_8_9_10': 'scan_translate_kind_8_9_10',
    'scan_compute_configuration_words': 'scan_compute_configuration_words',
    'scan_compute_four_key_values': 'scan_compute_four_key_values',
    'scan_compute_export_value': 'scan_compute_export_value',
    'scan_compute_paired_coefficients': 'scan_compute_paired_coefficients',
    'scan_compute_blended_curve': 'scan_compute_blended_curve',
    'stock_film_mode_tag': 'FUN_011c9000',
}
LINK = """
SECTIONS {
  . = 0x%08x;
  .state : { KEEP(*(.state)) }
  .text : { *(.text .text.*) }
  .rodata : { *(.rodata .rodata.*) }
  .data : { *(.data .data.*) }
  .bss : { *(.bss .bss.*) *(COMMON) }
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) *(.ARM.attributes) }
}
""" % REGION


def recipes_source(relative=True):
    """Jake's generator output as a C table. M52: with relative (the default), the four X100VI-only films are carried
    relative to PROVIA (film_transfer.py); relative=False reproduces the M51 adapter byte for byte."""
    profiles = json.loads(GENERATED.read_text())['profiles']
    if relative:
        profiles = film_transfer.apply(profiles)
    profiles = profiles + acros_recipes.recipes()
    fields = ('matrix', 'chroma', 'bounds', 'corrections', 'gains', 'segments')
    rows = []
    for profile in profiles:
        body = ','.join('{' + ','.join(str(v) for v in profile[k]) + '}' for k in fields)
        rows.append('{' + body + f",{profile['gain_source']},{{" + ','.join(str(v) for v in profile['points']) + '}},')
    return ('#include "x100t_film_processing.h"\n'
            '/* Generated from film-provenance.json. */\n'
            'const struct film_recipe film_recipes[FILM_COUNT] = {\n' + '\n'.join(rows) + '\n};\n'), profiles


def run(*argv):
    done = subprocess.run([str(a) for a in argv], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f'{Path(str(argv[0])).name} failed:\n{done.stdout}{done.stderr}')
    return done.stdout


def stock_addresses():
    table = symbols('firmware/x100t/1.11/facts.json')
    return {name: table[stock]['address'] for name, stock in CALLEES.items()}


def sites():
    table = symbols('firmware/x100t/1.11/facts.json')
    return [(name, table[routine]['address'] + offset, target)
            for name, routine, offset, target, _ in HOOKS]


def build(directory=None, defines=CARD_DEFINES, relative=True):
    BUILD = directory or globals()['BUILD']
    BUILD.mkdir(parents=True, exist_ok=True)
    text, profiles = recipes_source(relative)
    table = BUILD / 'recipes.gen.c'
    table.write_text(text)
    objects = []
    for source in (SOURCE / 'x100t_film_processing.c', table):
        target = BUILD / (source.stem + '.o')
        run(LLVM / 'clang.exe', *FLAGS, *[f'-D{name}' for name in defines], f'-I{SOURCE}', '-c', source, '-o', target)
        objects.append(target)
    thunks = BUILD / 'thunks.S'
    thunks.write_text(THUNKS.read_text().replace('#include "x70mod.h"\n', ''))
    run(LLVM / 'clang.exe', '--target=armv7a-none-eabi', '-marm', '-march=armv7-a', '-c', thunks,
        '-o', BUILD / 'thunks.o')
    objects.append(BUILD / 'thunks.o')
    script = BUILD / 'link.ld'
    script.write_text(LINK)
    elf = BUILD / 'film-processing.elf'
    stock = stock_addresses()
    run(DEV / 'arm-bin/arm-ld.exe', '-T', script, '--no-dynamic-linker', '-static', '--emit-relocs',
        *[f'--defsym={k}=0x{v:08x}' for k, v in stock.items()], '-o', elf, *objects)
    region = BUILD / 'emulated-ram-region.bin'
    run(LLVM / 'llvm-objcopy.exe', '-O', 'binary', elf, region)
    data = region.read_bytes()
    if not 0 < len(data) <= REGION_LIMIT - REGION:
        raise ValueError('Adapter does not fit its emulated region')
    named = {}
    for line in run(LLVM / 'llvm-nm.exe', elf).splitlines():
        match = re.fullmatch(r'([0-9a-f]{8}) (\S) (\S+)', line.strip())
        if match:
            named[match[3]] = int(match[1], 16)
    manifest = dict(status='EMULATED RAM ONLY: not installable', compiler=run(LLVM / 'clang.exe', '--version').splitlines()[0],
                    flags=FLAGS, region=hex(REGION), size=len(data), region_sha256=hashlib.sha256(data).hexdigest(),
                    state=hex(named['film_adapter']), symbols={k: hex(v) for k, v in sorted(named.items())},
                    profiles=[dict(name=p['name'], enum=p['enum'], **({'transfer': p['transfer']} if 'transfer' in p else {})) for p in profiles])
    (BUILD / 'manifest.json').write_text(json.dumps(manifest, indent=1))
    return manifest


def branch(site, target):
    delta = target - (site + 8)
    if delta % 4 or not -(1 << 25) <= delta < (1 << 25):
        raise ValueError(f'BL at {site:#x} cannot reach {target:#x}')
    return 0xeb000000 | ((delta >> 2) & 0xffffff)


class Adapter:
    """Installed adapter on one board. Every word write is checked against stock first."""
    STATE_WORDS = 4 + 3 * 12 + 11

    def __init__(self, board, manifest, directory=None):
        self.board, self.manifest, self.directory = board, manifest, directory or BUILD
        self.state = int(manifest['state'], 0)
        self.names = [name for name, _, _ in sites()]

    def install(self):
        board, manifest = self.board, self.manifest
        data = (self.directory / 'emulated-ram-region.bin').read_bytes()
        if hashlib.sha256(data).hexdigest() != manifest['region_sha256']:
            raise ValueError('Region differs from its manifest')
        if any(bytes(board.inspect_memory(REGION, len(data)))):
            raise ValueError('Emulated region is not empty')
        symbols_ = {k: int(v, 0) for k, v in manifest['symbols'].items()}
        words = []
        for name, site, target in sites():
            old = int.from_bytes(bytes(board.inspect_memory(site, 4)), 'little')
            if old >> 24 != 0xeb:
                raise ValueError(f'{name}: {site:#x} is not a BL')
            new = branch(site, symbols_[target])
            words.append(dict(hook=name, site=hex(site), old=hex(old), new=hex(new), target=target))
        board.write_memory(REGION, data)
        return_sites = struct.pack('<12I', *[site + 4 for _, site, _ in sites()])
        board.write_memory(self.state + 16, return_sites)
        for row in words:
            board.write_memory(int(row['site'], 0), struct.pack('<I', int(row['new'], 0)))
        return words

    def trace(self):
        """Rows from a FILM_TRACE build."""
        count = min(self.read()['trace_count'], 2048)
        raw = bytes(self.board.inspect_memory(0x4e0000, count * 64))
        names = ('sequence', 'site', 'dev', 'selected', 'w0e4', 'w0e8', 'w0ec', 'w104', 'w108', 'w114',
                 'c0', 'c1', 'c2', 'c3', 'sp', 'spare')
        by_site = {site + 4: name for name, site, _ in sites()}
        rows = []
        for values in struct.iter_unpack('<16I', raw):
            row = dict(zip(names, values))
            row['hook'] = by_site.get(row['site'], hex(row['site']))
            rows.append({k: hex(v) if isinstance(v, int) and k != 'sequence' else v for k, v in row.items()})
        return rows

    def select(self, trigger, film):
        self.board.write_memory(self.state + 4, struct.pack('<2I', trigger, film))

    def read(self):
        raw = struct.unpack(f'<{self.STATE_WORDS}I', bytes(self.board.inspect_memory(self.state, self.STATE_WORDS * 4)))
        return dict(magic=hex(raw[0]), trigger=raw[1], film=raw[2], unknown_site=hex(raw[3]),
                    calls=dict(zip(self.names, raw[16:28])), recipe_hits=dict(zip(self.names, raw[28:40])),
                    gain_context=dict(a=[hex(v) for v in raw[40:45]], b=[hex(v) for v in raw[45:50]]), trace_count=raw[50])


if __name__ == '__main__':
    print(json.dumps({k: v for k, v in build().items() if k != 'symbols'}, indent=1))
