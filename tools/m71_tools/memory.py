# SPDX-License-Identifier: GPL-2.0-or-later
"""M71: mod image memory measurements from the build's own ELF and layout (X100T_M71_MEMORY_OPTIMIZATION.md). Read only.

    python reports/m71_tools/memory.py BUILD_DIR OUT.json

BUILD_DIR is a still_effects build (fx.elf, fx.bin, layout.json); M71 measures reports/grain-arm/build/m68-final, the
build whose fx.bin is the current image (sha256 e9a1f9b4...2dcc9, 306,168 bytes). Measured, not applied:
  - sections and the 25 largest symbols (llvm-nm --print-size);
  - identical-function candidates: distinct function bodies (aliases at one address count once) whose bytes are
    identical (what identical-code folding could remove; each extra copy counts, the first is kept);
  - zero runs of 64 bytes or more inside the loaded image (data that could become .bss or be compressed);
  - how much of fx.bin is .bss that objcopy writes as zeros (still_effects.build passes
    --set-section-flags .bss=alloc,load,contents);
  - the image's distance to the 327,680-byte card budget."""
import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

LLVM = Path('<DEV>/llvm-mingw-20261020-ucrt-x86_64/bin')
BUDGET = 327_680


def main(build, out):
    build = Path(build)
    image = (build / 'fx.bin').read_bytes()
    layout = json.loads((build / 'layout.json').read_text())
    nm = subprocess.run([str(LLVM / 'llvm-nm.exe'), '--print-size', '--size-sort', str(build / 'fx.elf')],
                        check=True, capture_output=True, text=True).stdout.split('\n')
    syms = []
    for line in nm:
        p = line.split()
        if len(p) == 4:
            syms.append(dict(address=int(p[0], 16), size=int(p[1], 16), type=p[2], name=p[3]))
    sections = layout['sections']
    lo = layout['start']                     # fx.bin starts at the image start (layout.json 'start')
    groups = defaultdict(list)
    seen = set()
    for s in syms:
        if s['address'] in seen:                 # aliases (memcpy4/memcpy8) share one body: not a fold
            continue
        seen.add(s['address'])
        if s['type'] in 'tT' and s['size'] >= 16:
            off = s['address'] - lo
            if 0 <= off and off + s['size'] <= len(image):
                groups[hashlib.sha256(image[off:off + s['size']]).hexdigest()].append(s)
    folds = [dict(size=g[0]['size'], names=[s['name'] for s in g]) for g in groups.values() if len(g) > 1]
    zero, run = [], 0
    for i, b in enumerate(image + b'\1'):
        if b == 0:
            run += 1
            continue
        if run >= 64:
            zero.append(dict(offset=i - run, size=run))
        run = 0
    res = dict(image_bytes=len(image), image_sha256=hashlib.sha256(image).hexdigest(), budget=BUDGET,
               headroom=BUDGET - len(image), sections=sections,
               largest=[dict(name=s['name'], size=s['size'], type=s['type']) for s in syms[-25:][::-1]],
               identical_functions=folds, identical_function_savings=sum(f['size'] * (len(f['names']) - 1) for f in folds),
               zero_runs_64=len(zero), zero_run_bytes=sum(z['size'] for z in zero),
               bss_in_image=sum(x['size'] for x in sections if x['name'] == '.bss'),
               largest_zero_runs=sorted(zero, key=lambda z: -z['size'])[:10])
    Path(out).write_text(json.dumps(res, indent=1))
    print({k: v for k, v in res.items() if k not in ('sections', 'largest', 'identical_functions', 'largest_zero_runs')})
    print('sections', [(s['name'], s['size']) for s in sections])
    print('largest', [(s['name'], s['size']) for s in res['largest'][:12]])
    print('folds', folds[:8])
    print('zero', res['largest_zero_runs'][:6])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
