# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track F (X100T_M83_COMPILER_OPTIMIZATION.md): the linked mem* routines of one configuration, read only. Builds
the image (level from argv: base | oz, as build_matrix.py), disassembles memcpy, memset and the __aeabi_mem* entries,
and records each routine's size, its direct calls and whether any calls itself or another mem* routine (a loop the
compiler turned back into a call would recurse). Also lists every mod function that calls a mem* routine.

    X100T_THUMB=... python reports/m83_tools/mem_review.py NAME base|oz"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import PROV  # noqa: E402  (installs the guard)
from m82_tools import interworking_audit as m82  # noqa: E402
import m83_tools.build_matrix as bm  # noqa: E402

MEM = ('memcpy', 'memset', '__aeabi_memcpy', '__aeabi_memcpy4', '__aeabi_memcpy8', '__aeabi_memclr', '__aeabi_memclr4',
       '__aeabi_memclr8', '__aeabi_memset', '__aeabi_memmove', 'memmove')


def main(name, level):
    from x100t_dev import still_effects as S
    if level == 'oz':                               # as build_matrix.py's INNER
        S.SIZE_OPTIMIZED = S.SIZE_OPTIMIZED | frozenset(bm.COLD)
        S.THUMB_ALLOWED = S.SIZE_OPTIMIZED
    code, _ = S.build()
    elf = S.WORK / 'fx.elf'
    syms = {}
    for f in (l.split() for l in m82.tool('llvm-readelf.exe', '--symbols', '--wide', elf).splitlines()):
        if len(f) >= 8 and f[3] == 'FUNC':
            syms.setdefault(f[7], (int(f[1], 16) & ~1, int(f[2])))
    dis = m82.tool('llvm-objdump.exe', '-d', '--triple=armv7r-none-eabi', '--mcpu=cortex-r4', elf)
    current, calls = None, {}
    for line in dis.splitlines():
        m = re.match(r'^[0-9a-f]+ <([^>]+)>:', line)
        if m:
            current = m.group(1)
            calls.setdefault(current, [])
            continue
        m = re.search(r'\b(bl|blx|b)\s+0x[0-9a-f]+ <([^>+]+)', line)
        if m and current:
            calls[current].append(m.group(2))
    rows = {n: dict(address=hex(syms[n][0]), size=syms[n][1], calls=sorted(set(calls.get(n, []))))
            for n in MEM if n in syms}
    for n in ('memcpy', 'memset'):                  # the loops themselves must call nothing
        if n in rows and rows[n]['calls']:
            raise SystemExit(f'{n} calls {rows[n]["calls"]}')
    users = sorted(f for f, cs in calls.items() if set(cs) & set(MEM) and f not in MEM)
    out = dict(level=level, image=len(code), thumb=sorted(S.THUMB), routines=rows, callers=len(users), caller_names=users)
    (PROV / 'compiler').mkdir(parents=True, exist_ok=True)
    (PROV / 'compiler' / f'mem-{name}.json').write_text(json.dumps(out, indent=1))
    print(name, len(code), {n: (r['size'], r['calls']) for n, r in rows.items()}, 'callers', len(users))


if __name__ == '__main__':
    main(*sys.argv[1:3])
