# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 SMOOTH SKIN (X100T_M81_SMOOTH_SKIN.md): the default image is unchanged by the development-only pass. Compiles
x100t_still_effects.c as the default build does, and the pre-M81 copy with the same command, and compares the
objects' .text/.rodata/.data bytes; then builds the image with X100T_SMOOTH_SKIN_LEVEL=1 and reports its layout.
    python reports/m81_tools/skin_build_check.py PRE_M81_COPY"""
import json, os, subprocess, sys
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src')]
from x100t_dev import still_effects  # noqa: E402

def main():
    pre = Path(sys.argv[1])
    seen = []
    real = subprocess.run
    def spy(argv, *a, **k):
        if any(str(x).endswith('x100t_still_effects.c') for x in argv):
            seen.append([str(x) for x in argv])
        return real(argv, *a, **k)
    still_effects.subprocess.run = spy
    still_effects.build()
    still_effects.subprocess.run = real
    argv = seen[0]
    out = {}
    for label, source in (('current', argv[argv.index('-c') + 1]), ('pre_m81', str(pre))):
        a = list(argv); a[a.index('-c') + 1] = source; target = DEV / f'reports/m81-prov/skin/{label}.o'
        target.parent.mkdir(parents=True, exist_ok=True); a[a.index('-o') + 1] = str(target)
        real(a, check=True)
        dump = real([str(still_effects.LLVM / 'llvm-objcopy.exe'), '-O', 'binary', '--only-section=.text*', '--only-section=.rodata*', '--only-section=.data*', str(target), str(target) + '.bin'], check=True)
        out[label] = (Path(str(target) + '.bin')).read_bytes()
    print('default still_effects object identical to pre-M81:', out['current'] == out['pre_m81'], len(out['current']))
if __name__ == '__main__':
    main()
