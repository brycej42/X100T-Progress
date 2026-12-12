# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 memory accounting of one mod build (X100T_M66_MEMORY_ACCOUNTING.md): sections of fx.elf, the image size, each
object's sections, the largest symbols and the STATE blocks. Read only; nothing is built here.

Usage: python reports/m66_tools/memory_accounting.py WORK_DIR OUT.json
WORK_DIR is a still_effects build directory (reports/grain-arm/build/<pid> or the X100T_FX_WORK name)."""
import json
import re
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import memory_layout  # noqa: E402

LLVM = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
REGION = 327_680


def tool(name, *args):
    return subprocess.run([str(LLVM / name), *map(str, args)], capture_output=True, text=True, check=True).stdout


def sections(path):
    out = {}
    for line in tool('llvm-readelf.exe', '-S', '-W', path).splitlines():
        m = re.match(r'\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+[0-9a-f]+\s+([0-9a-f]+)', line)
        if m and m.group(1).startswith('.'):
            out[m.group(1)] = dict(address=int(m.group(2), 16), size=int(m.group(3), 16))
    return out


def symbols(path):
    rows = []
    for line in tool('llvm-nm.exe', '-S', '--size-sort', path).splitlines():
        parts = line.split()
        if len(parts) == 4:
            rows.append(dict(address=int(parts[0], 16), size=int(parts[1], 16), kind=parts[2], name=parts[3]))
    return rows


def main():
    work, out = Path(sys.argv[1]), Path(sys.argv[2])
    elf = work / 'fx.elf'
    image = work / 'fx.bin'
    secs = sections(elf)
    objects = {}
    for obj in sorted(work.glob('*.o')):
        objects[obj.stem] = {name: s['size'] for name, s in sections(obj).items()
                             if name.startswith(('.text', '.rodata', '.data', '.bss', '.state'))}
    per_object = {name: dict(text=sum(v for k, v in s.items() if k.startswith(('.text', '.rodata'))),
                             data=sum(v for k, v in s.items() if k.startswith('.data')),
                             bss=sum(v for k, v in s.items() if k.startswith('.bss')),
                             state=sum(v for k, v in s.items() if k.startswith('.state')))
                  for name, s in objects.items()}
    syms = symbols(elf)
    blocks = [dict(offset=hex(o), bytes=b, name=n) for o, b, n, *_ in memory_layout.STATE_BLOCKS]
    report = dict(elf=str(elf), image_bytes=image.stat().st_size if image.exists() else None, region=REGION,
                  sections={k: v['size'] for k, v in secs.items()}, objects=per_object,
                  largest=[s for s in sorted(syms, key=lambda s: -s['size'])[:40]],
                  state_blocks=blocks, state_blocks_end=hex(memory_layout.check_state_blocks()))
    if report['image_bytes']:
        report['headroom'] = REGION - report['image_bytes']
    out.write_text(json.dumps(report, indent=1) + '\n')
    print(json.dumps({k: report[k] for k in ('image_bytes', 'headroom', 'sections')}, indent=1))


if __name__ == '__main__':
    main()
