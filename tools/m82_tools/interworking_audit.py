# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 (X100T_M82_INTERWORKING_AUDIT.md): build the image with X100T_THUMB as given, then audit every cross-state edge.

    X100T_THUMB="x100t_fx_profiles.c ..." python reports/m82_tools/interworking_audit.py OUT.json

1. Direct branches: every b/bl/blx with an immediate target in the linked image, disassembled with its mapping symbols
   ($a/$t). The source state comes from the mapping symbol, the target state from the target function's ELF symbol
   (FUNC, bit 0). An ARM bl or b to a Thumb function, or a Thumb bl or b.w to an ARM function, is a defect; blx must
   cross states. A target outside the image is stock firmware, which is ARM (M82: the first all-Thumb replay ran stock
   in Thumb state because this check covered only the image's own functions). Linker veneers (symbols with from_arm/from_thumb/veneer) are listed.
2. Data words: every R_ARM_ABS32 relocation in the objects that names a function; the linked word must carry bit 0
   exactly when the function is Thumb.
3. Installer reach: every symbol the Python installers write as a branch or handler (the literal names and the site
   tables) must be ARM; ArmSymbols refuses Thumb ones at install time, this lists them statically.
4. Assembly: every bl/b in the .S objects whose target is a Thumb function (resolved by the linker into blx or a veneer)."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import still_effects as S  # noqa: E402

LLVM = S.LLVM


def tool(name, *args):
    return subprocess.run([str(LLVM / name), *map(str, args)], check=True, capture_output=True, text=True).stdout


def main(out):
    code, symbols = S.build()
    elf = S.WORK / 'fx.elf'
    funcs = {}
    for f in (line.split() for line in tool('llvm-readelf.exe', '--symbols', '--wide', elf).splitlines()):
        if len(f) >= 8 and f[3] == 'FUNC':
            funcs.setdefault(int(f[1], 16) & ~1, (f[7], bool(int(f[1], 16) & 1)))
    # Every linker-made veneer or thunk, once (the FUNC table and the symbol map both name each one).
    veneers = sorted({n for _, (n, _) in funcs.items() if re.search(r'from_arm|from_thumb|veneer|Thunk', n)} |
                     {n for n in symbols if re.search(r'from_arm|from_thumb|veneer|Thunk', n)})
    dis = tool('llvm-objdump.exe', '-d', '--triple=armv7r-none-eabi', '--mcpu=cortex-r4', elf)
    state, edges, bad, stock_edges = None, [], [], 0
    branch = re.compile(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2,8}\s+){1,2}\s*(bl|blx|b|b\.w|bl\.w)(?:\w*)?\s+(?:#-?0x[0-9a-f]+\s+)?<?(?:0x)?([0-9a-f]+)')
    # The state each address is decoded in (the disassembler follows the $a/$t mapping symbols): a 4-byte word printed
    # as one 8-digit group is ARM, halfword groups are Thumb. Labels of every type are targets, not only FUNC symbols
    # (M82: an untyped assembly label reached from Thumb code was missed, run m82-tq-thumb-m50-fav-assign).
    decoded, labels = {}, {}
    for line in dis.splitlines():
        m = re.match(r'^([0-9a-f]{8}) <(.+)>:$', line)
        if m:
            labels[int(m.group(1), 16)] = m.group(2)
            continue
        m = re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}\S', line)
        if m:
            groups = m.group(2).split()
            if groups and all(len(g) == 4 for g in groups):
                decoded[int(m.group(1), 16)] = True
            elif len(groups) == 1 and len(groups[0]) == 8:
                decoded[int(m.group(1), 16)] = False
    current = None
    for line in dis.splitlines():
        m = re.match(r'^([0-9a-f]{8}) <(.+)>:$', line)
        if m:
            current = m.group(2)
            continue
        m = re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}(\S+)\s+(.*)$', line)
        if not m:
            continue
        addr, raw, op, rest = int(m.group(1), 16), m.group(2), m.group(3), m.group(4)
        thumb_src = len(raw.replace(' ', '')) in (4,) or (len(raw.split()) == 2 and all(len(x) == 4 for x in raw.split()))
        base = op.split('.')[0]
        if base not in ('b', 'bl', 'blx') and not re.match(r'^b(eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|hs|lo)$', base):
            continue
        t = re.search(r'0x([0-9a-f]+)', rest)
        if not t or 'r' in rest.split(';')[0].split()[0:1]:
            continue
        target = int(t.group(1), 16)
        if not S.CODE <= target < S.CODE + len(code):
            name, thumb_dst = 'stock:%#x' % target, False    # stock firmware is ARM code
            stock_edges += 1
        elif target & ~1 in funcs:
            name, thumb_dst = funcs[target & ~1]
        elif target & ~1 in labels and labels[target & ~1] != current:
            name, thumb_dst = labels[target & ~1], decoded.get(target & ~1, False)
        else:
            continue       # branch inside a function (local labels) stays in state
        src_fn = funcs.get(addr) or None
        edge = dict(at=hex(addr), in_function=current, op=op, source='thumb' if thumb_src else 'arm', target=name,
                    target_state='thumb' if thumb_dst else 'arm')
        crossing = thumb_src != thumb_dst
        ok = (base == 'blx') == crossing if base in ('bl', 'blx') else not crossing
        if crossing:
            edges.append(edge)
        if not ok:
            bad.append(edge)
    # linker thunks (lld names them __ARMv7ABSLongThunk_<target> and the like): each must enter its target in the
    # target's state: movw/movt of the address with bit 0 set for a Thumb target, then bx
    thunk_rows = []
    syms = {f[7]: int(f[1], 16) for f in (l.split() for l in tool('llvm-readelf.exe', '--symbols', '--wide', elf).splitlines())
            if len(f) >= 8 and re.fullmatch(r'[0-9a-f]+', f[1])}
    for name in sorted(n for n in syms if 'Thunk_' in n):
        target = name.split('Thunk_', 1)[1]
        text = tool('llvm-objdump.exe', '-d', '--triple=armv7r-none-eabi', '--mcpu=cortex-r4',
                    '--disassemble-symbols=' + name, elf)
        lo = re.search(r'movw\s+r12, #0x([0-9a-f]+)', text)
        hi = re.search(r'movt\s+r12, #0x([0-9a-f]+)', text)
        loaded = (int(hi.group(1), 16) << 16 | int(lo.group(1), 16)) if lo and hi else None
        want = syms.get(target)
        thunk_rows.append(dict(thunk=name, target=target, loaded=hex(loaded) if loaded is not None else None,
                               symbol=hex(want) if want is not None else None, bx='bx\tr12' in text or 'bx r12' in text,
                               ok=loaded is not None and loaded == want and ('bx' in text)))
    bad += [dict(thunk=r) for r in thunk_rows if not r['ok']]
    # data words naming functions: in the linked image, a word naming a Thumb function must be its address | 1, and the
    # even address must not appear as a word (a pointer that would enter Thumb code in ARM state)
    import struct
    image = code
    base = S.CODE
    words_in = struct.unpack_from('<%dI' % (len(image) // 4), image)
    named = set()
    for obj in sorted(S.WORK.glob('*.o')):
        for line in tool('llvm-readelf.exe', '--relocs', '--wide', obj).splitlines():
            f = line.split()
            if len(f) >= 5 and f[2] == 'R_ARM_ABS32':
                named.add(f[4])
    by_name = {n: (a, st) for a, (n, st) in funcs.items()}
    words, word_bad = 0, []
    for name in sorted(named & set(by_name)):
        address, thumb = by_name[name]
        odd, even = words_in.count(address | 1), words_in.count(address)
        words += 1
        if thumb and (even or not odd):
            word_bad.append(dict(name=name, odd=odd, even=even))
        if not thumb and odd:
            word_bad.append(dict(name=name, odd=odd, even=even, note='odd word naming an ARM function'))
    thumb_names = set(symbols.thumb)
    installer = set(re.findall(r"symbols\['([A-Za-z0-9_]+)'\]", (DEV / 'src/x100t_dev/still_effects.py').read_text()))
    for table in ('SHAPE_SITES', 'PLAYBACK_SITES', 'RAF_SITES'):
        installer |= {entry for _, (_, entry) in getattr(S, table).items()}
    installer |= set(getattr(S, 'TAB_DRAW_SITES', {}).values()) | {n for _, (_, n) in getattr(S, 'CONFIRM_SLOTS', {}).items()}
    installer |= {'x100t_read_entry', 'x100t_write_entry', 'x100t_apply_entry'}
    film_menu = set(re.findall(r"'([a-z_]+_thunk)'", (DEV / 'src/x100t_dev/film_menu.py').read_text()))
    result = dict(thumb_files=sorted(S.THUMB), image_bytes=len(code), headroom=327680 - len(code),
                  thumb_functions=len(thumb_names), veneers=veneers, thunks=thunk_rows, stock_branches=stock_edges, crossing_edges=len(edges), defects=bad,
                  function_words=words, function_word_defects=word_bad,
                  installer_symbols=len(installer), installer_thumb=sorted(installer & thumb_names),
                  film_menu_thunks=sorted(film_menu), film_menu_thumb=sorted(film_menu & thumb_names),
                  edges=edges)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(result, indent=1))
    print({k: v for k, v in result.items() if k != 'edges'})


if __name__ == '__main__':
    main(sys.argv[1])
