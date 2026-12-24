# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track G (X100T_M81_CHROME_TABLE_OPTIMIZATION.md): what Thumb-2 would save on the size-optimized files, measured
only. Recompiles each SIZE_OPTIMIZED source (and every other mod source, for reference) exactly as the default build
does, then with -mthumb in place of -marm, and reports .text + .rodata + .data per object. Nothing is linked or
installed; the default build is unchanged. -> reports/m81-prov/memory/thumb.json"""
import json, subprocess, sys
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src')]
from x100t_dev import still_effects  # noqa: E402

OUT = DEV / 'reports/m81-prov/memory'


def sizes(obj):
    text = subprocess.run([str(still_effects.LLVM / 'llvm-size.exe'), '-A', str(obj)], check=True, capture_output=True, text=True).stdout
    total = {'text': 0, 'rodata': 0, 'data': 0, 'bss': 0}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            for k in total:
                if parts[0].startswith('.' + k):
                    total[k] += int(parts[1])
    return total


def main():
    seen = []
    real = subprocess.run
    def spy(argv, *a, **k):
        if str(argv[0]).endswith('clang.exe'):
            seen.append([str(x) for x in argv])
        return real(argv, *a, **k)
    still_effects.subprocess.run = spy
    still_effects.build()
    still_effects.subprocess.run = real
    OUT.mkdir(parents=True, exist_ok=True)
    rows = {}
    for argv in seen:
        source = Path(argv[argv.index('-c') + 1])
        if source.suffix != '.c':
            continue
        row = {'optimization': next((x for x in argv if x in ('-Oz', '-Os')), '-O2')}
        for mode in ('arm', 'thumb'):
            a = list(argv)
            if mode == 'thumb':
                a[a.index('-marm')] = '-mthumb'
            target = OUT / f'{source.parent.name}-{source.stem}.{mode}.o'
            a[a.index('-o') + 1] = str(target)
            real(a, check=True, capture_output=True)
            row[mode] = sizes(target)
        code = lambda m: row[m]['text'] + row[m]['rodata'] + row[m]['data']
        row['saving'] = code('arm') - code('thumb')
        rows[f'{source.parent.name}/{source.name}'] = row
    size_opt = {k: v for k, v in rows.items() if Path(k).name in still_effects.SIZE_OPTIMIZED}
    summary = {'size_optimized_saving': sum(v['saving'] for v in size_opt.values()),
               'all_c_saving': sum(v['saving'] for v in rows.values()), 'objects': rows}
    (OUT / 'thumb.json').write_text(json.dumps(summary, indent=1) + '\n')
    print('size-optimized files:', {k: v['saving'] for k, v in size_opt.items()}, 'total', summary['size_optimized_saving'])
    print('all C objects total', summary['all_c_saving'])
if __name__ == '__main__':
    main()
