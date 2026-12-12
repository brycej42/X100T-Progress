# SPDX-License-Identifier: GPL-2.0-or-later
"""M66: resolve M65's unexplained -1,024-byte .bss difference against X100T_M64_MEMORY_ACCOUNTING.md.

Finds the actual M63, M64 and M65 build directories by the fx.bin identities their reports name, reads each fx.elf's
section table (llvm-readelf -S) and its zero-initialized symbols (llvm-nm -S, types b/B), and prints the section
sizes, the image arithmetic and the symbol differences.

Usage: python reports/m66_tools/bss_discrepancy.py > reports/m66-prov/bss-discrepancy.txt (needs env.sh for llvm)"""
import hashlib
import re
import subprocess
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
BUILD = DEV / 'reports/grain-arm/build'
BUILDS = {'M63': (292116, None), 'M64': (302700, '47831fdd0bcff0a2561f24e5416fa8ca67332ec6379d7cafd8d97b9b5a5043f8'),
          'M65': (303500, '01d83f377a185164'), 'M66': (304664, '627ef8979455f18d')}   # M66: the final plan's build (m66-final)
REPORTED = {'M63': dict(text=97896, bss=194164), 'M64': dict(text=103716, bss=199948), 'M65': dict(text=104508, bss=198924),
            'M66': dict(text=105668, bss=198936)}   # M66: X100T_M66_MEMORY_ACCOUNTING.md (measured, as reported)


def find(size, digest):
    for fx in sorted(BUILD.glob('*/fx.bin'), key=lambda p: p.stat().st_mtime, reverse=True):
        if fx.stat().st_size == size and (digest is None or hashlib.sha256(fx.read_bytes()).hexdigest().startswith(digest)):
            return fx.parent
    raise SystemExit('no build of %d bytes' % size)


def sections(elf):
    out = {}
    for line in subprocess.run(['llvm-readelf', '-S', str(elf)], capture_output=True, text=True, check=True).stdout.splitlines():
        m = re.search(r'\]\s+(\.\S+)\s+\S+\s+([0-9a-f]{8})\s+[0-9a-f]+\s+([0-9a-f]+)', line)
        if m:
            out[m.group(1)] = (int(m.group(2), 16), int(m.group(3), 16))
    return out


def bss_symbols(elf):
    rows = {}
    for line in subprocess.run(['llvm-nm', '-S', str(elf)], capture_output=True, text=True, check=True).stdout.splitlines():
        f = line.split()
        if len(f) == 4 and f[2] in 'bB':
            rows.setdefault(f[3], []).append(int(f[1], 16))
    return {k: sorted(v) for k, v in rows.items()}


def main():
    syms = {}
    for name, (size, digest) in BUILDS.items():
        d = find(size, digest)
        s = sections(d / 'fx.elf')
        text, bss = s['.text'][1], s['.bss'][1]
        image = s['.bss'][0] + bss - 0x5a0000
        print('%s build %s fx.bin %d sha %s' % (name, d.name, size, hashlib.sha256((d / 'fx.bin').read_bytes()).hexdigest()))
        print('  measured .text %d .bss %d .state_bss %d; .bss end - 0x5a0000 = %d (image %s)' % (
            text, bss, s['.state_bss'][1], image, 'equal' if image == size else 'DIFFERS'))
        print('  reported .text %d .bss %d: .text %s, .bss %+d' % (REPORTED[name]['text'], REPORTED[name]['bss'],
              'equal' if REPORTED[name]['text'] == text else 'DIFFERS', REPORTED[name]['bss'] - bss))
        syms[name] = bss_symbols(d / 'fx.elf')
    for a, b in (('M63', 'M64'), ('M64', 'M65'), ('M65', 'M66')):
        diff = {k: (syms[a].get(k, []), syms[b].get(k, [])) for k in set(syms[a]) | set(syms[b]) if syms[a].get(k) != syms[b].get(k)}
        total = sum(sum(v[1]) - sum(v[0]) for v in diff.values())
        print('%s -> %s zero-initialized symbols changed: %s; sum %+d' % (a, b, dict(sorted(diff.items())) or 'none', total))


if __name__ == '__main__':
    main()
