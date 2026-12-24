# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track E (X100T_M82_STACK_MEASUREMENTS.md): static stack bound of the mod's entry points. Every C source is
compiled again with the build's own flags plus -fstack-usage (codegen is unchanged: the linked image is compared with
a build without it); assembly functions' frames come from their push/sub sp instructions. The call graph is the linked
image's direct BL/BLX/B edges between mod functions. The bound of a function is its frame plus the largest bound of
its mod callees; calls into stock and indirect calls are listed with the depth at which they are made (their own
depth is stock's and is not included). Recursion or a missing frame refuses.

    python reports/m82_tools/stack_static.py OUT.json"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import still_effects as S  # noqa: E402

ENTRIES = {
    'still pass (shooting and RAW CONVERSION)': 'x100t_fx_begin',
    'pass start': 'x100t_fx_start', 'pass submit': 'x100t_fx_submit', 'quality prepared': 'x100t_fx_quality_prepared',
    'settings tick (load/save)': 'fx_settings_tick', 'recipe save (serialization)': 'fx_recipe_save_run',
    'recipe apply (recall)': 'fx_recipe_apply_stock', 'favorite run': 'fx_favorite_run', 'manage run': 'fx_manage_run',
    'directory scan': 'fx_directory_scan', 'films load': 'fx_films_load',
    'playback allowed': 'x100t_playback_allowed', 'playback class': 'x100t_playback_class',
    'playback RESIZE parameters': 'x100t_playback_resize', 'playback size code': 'x100t_playback_size_code',
    'encoder size index': 'x100t_playback_encode_index', 'RAF records': 'x100t_raf_records',
    # the still pass's stages, where the compiler kept them as functions
    **{f'stage {n}': n for n in ('clarity', 'chrome', 'vignette', 'smooth_skin', 'grain', 'halation', 'light_leaks', 'mono_color',
                                  'film_borders', 'negative', 'date_stamp')},
}


def main(out):
    real = subprocess.run
    def run(argv, *a, **k):
        if argv and str(argv[0]).endswith('clang.exe') and '-c' in argv and not str(argv[argv.index('-c') + 1]).endswith('.S'):
            argv = [*argv[:1], '-fstack-usage', *argv[1:]]
        return real(argv, *a, **k)
    plain, _ = S.build()
    S.subprocess.run = run
    try:
        code, symbols = S.build()
    finally:
        S.subprocess.run = real
    assert code == plain, '-fstack-usage changed the image'
    frames = {}
    for su in S.WORK.glob('*.su'):
        for line in su.read_text().splitlines():
            loc, size, kind = line.rsplit('\t', 2)
            frames[loc.rsplit(':', 1)[-1]] = (int(size), kind)
    elf = S.WORK / 'fx.elf'
    dis = subprocess.run([str(S.LLVM / 'llvm-objdump.exe'), '-d', '--triple=armv7r-none-eabi', '--mcpu=cortex-r4', str(elf)],
                         capture_output=True, text=True).stdout
    funcs, calls, stock, indirect, asm_frames = {}, {}, {}, {}, {}
    current = None
    lo, hi = S.CODE, S.CODE + len(code)
    for line in dis.splitlines():
        m = re.match(r'^([0-9a-f]{8}) <(.+)>:$', line)
        if m:
            current = m.group(2)
            funcs[int(m.group(1), 16)] = current
            calls.setdefault(current, set()); stock.setdefault(current, set()); indirect.setdefault(current, 0)
            continue
        m = re.match(r'^\s*[0-9a-f]+:\s+[0-9a-f ]+?\s{2,}(\S+)\s+(.*)$', line)
        if not m or current is None:
            continue
        op, rest = m.group(1), m.group(2)
        base = op.split('.')[0]
        if base in ('push', 'stmdb') and ('sp!' in rest or base == 'push'):
            regs = re.search(r'\{(.*)\}', rest)
            if regs:
                n = 0
                for part in regs.group(1).split(','):
                    part = part.strip()
                    if '-' in part:
                        a, b = part.split('-')
                        n += int(re.sub(r'\D', '', b) or 0) - int(re.sub(r'\D', '', a) or 0) + 1
                    elif part:
                        n += 1
                asm_frames[current] = asm_frames.get(current, 0) + 4 * n
        if base == 'sub' and rest.startswith('sp, sp, #'):
            v = re.search(r'#(0x[0-9a-f]+|\d+)', rest)
            asm_frames[current] = asm_frames.get(current, 0) + int(v.group(1), 0)
        if base in ('bl', 'blx', 'b') or (base.startswith('b') and base[1:] in ('eq', 'ne', 'lt', 'ge', 'gt', 'le', 'hi', 'ls', 'cs', 'cc', 'mi', 'pl')):
            t = re.search(r'0x([0-9a-f]+)', rest)
            if base in ('bl', 'blx') and re.match(r'r\d+|lr|ip', rest.strip()):
                indirect[current] += 1
                continue
            if not t:
                continue
            target = int(t.group(1), 16)
            if not lo <= target < hi:
                if base in ('bl', 'blx') or base == 'b':
                    stock[current].add(target)
                continue
            name = funcs.get(target & ~1) or funcs.get(target)
            if name is None:
                tm = re.search(r'<([^>+]+)>', rest)
                name = tm.group(1) if tm and '+' not in tm.group(0) else None
            if name and name != current:
                calls[current].add(name)
    def frame(name):
        base = re.sub(r'^__.*Thunk_', '', name)
        if name in frames:
            return frames[name][0], frames[name][1]
        if name.startswith('__') and 'Thunk' in name:
            return 0, 'thunk'
        if name in asm_frames:
            return asm_frames[name], 'assembly'
        return 0, 'leaf (no push)'
    memo, active = {}, set()
    def bound(name):
        if name in memo:
            return memo[name]
        if name in active:
            raise ValueError('recursion through %s' % name)
        active.add(name)
        size, kind = frame(name)
        best, path = 0, []
        for callee in calls.get(name, ()):
            b, p = bound(callee)
            if b > best:
                best, path = b, p
        active.discard(name)
        memo[name] = (size + best, [f'{name} {size} ({kind})'] + path)
        return memo[name]
    rows = []
    for label, entry in ENTRIES.items():
        if entry not in calls:
            rows.append(dict(entry=label, function=entry, linked=False))
            continue
        total, path = bound(entry)
        reach, seen = [entry], {entry}
        while reach:
            f = reach.pop()
            for c in calls.get(f, ()):
                if c not in seen:
                    seen.add(c); reach.append(c)
        rows.append(dict(entry=label, function=entry, linked=True, bound=total, deepest_path=path,
                         reaches=len(seen), stock_calls=sorted({hex(t) for f in seen for t in stock.get(f, ())}),
                         indirect_calls=sum(indirect.get(f, 0) for f in seen),
                         dynamic_frames=sorted(f for f in seen if frames.get(f, (0, ''))[1] not in ('static', '') and f in frames)))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(dict(image=len(code), thumb=sorted(S.THUMB), frames_su=len(frames), rows=rows), indent=1))
    for r in rows:
        print(r['entry'], r.get('bound'), 'B;', r.get('reaches'), 'fns;', len(r.get('stock_calls', [])), 'stock targets;', r.get('indirect_calls'), 'indirect;', (r.get('deepest_path') or [])[:4], r.get('dynamic_frames'))


if __name__ == '__main__':
    main(sys.argv[1])
