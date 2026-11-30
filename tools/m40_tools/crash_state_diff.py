# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 Gate 2: compare the candidate-region dumps taken at the start of power-off (crash_probe.py) between the variants
that crash and those that do not. Reports, per 4-byte word, where every crashing run differs from every non-crashing
run (or the crashing runs agree among themselves and the others agree among themselves on a different value), and maps
each word to the mod symbol containing it (from a current build's fx.elf, chosen by its text bytes matching the dump).
Read only; offline. No camera.

Usage: python reports/m40_tools/crash_state_diff.py OUTPUT.json CRASH_RUN[,...] OK_RUN[,...]"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import still_effects as SE  # noqa: E402

BASE = 0x4D0000
RUNS = DEV / 'reports/custom-run'


def dump(name):
    return np.frombuffer((RUNS / name / 'poweroff-candidate.bin').read_bytes(), dtype='<u4')


def symbols(code_bytes):
    """(address, size, name) of the mod build whose loaded text equals the dumped text."""
    for elf in sorted((DEV / 'reports/grain-arm/build').glob('*/fx.elf'), key=lambda p: p.stat().st_mtime, reverse=True):
        binary = (elf.parent / 'fx.bin').read_bytes()
        if code_bytes[:0x1000] != binary[:0x1000]:
            continue
        out = subprocess.run([str(SE.LLVM / 'llvm-nm.exe'), '-S', '-n', str(elf)], capture_output=True, text=True).stdout
        rows = []
        for line in out.splitlines():
            parts = line.split()
            if len(parts) == 4:
                rows.append((int(parts[0], 16), int(parts[1], 16), parts[3]))
        return str(elf), rows
    return None, []


def owner(rows, address):
    for start, size, name in rows:
        if start <= address < start + max(size, 1):
            return name
    return None


def main():
    output, crash, ok = Path(sys.argv[1]), sys.argv[2].split(','), sys.argv[3].split(',')
    c = np.stack([dump(n) for n in crash])
    o = np.stack([dump(n) for n in ok])
    crash_same = np.all(c == c[0], axis=0)
    ok_same = np.all(o == o[0], axis=0)
    separating = crash_same & ok_same & (c[0] != o[0])
    any_diff = ~np.all(np.concatenate([c, o]) == c[0], axis=0)
    code = (RUNS / crash[0] / 'poweroff-candidate.bin').read_bytes()[SE.CODE - BASE:]
    elf, rows = symbols(code)
    words = []
    for index in np.flatnonzero(separating):
        address = BASE + 4 * int(index)
        words.append(dict(address=hex(address), crash=hex(int(c[0][index])), ok=hex(int(o[0][index])), symbol=owner(rows, address)))
    groups = {}
    for w in words:
        groups.setdefault(w['symbol'] or ('unmapped %s' % w['address'][:-3]), []).append(w['address'])
    out = dict(crash_runs=crash, ok_runs=ok, elf=elf, words_differing_anywhere=int(any_diff.sum()),
               separating_words=len(words), by_symbol={k: dict(count=len(v), first=v[0], last=v[-1]) for k, v in sorted(groups.items())},
               words=words[:400])
    output.write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k not in ('words', 'by_symbol')})
    for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:25]:
        print(' ', k, len(v), v[0])


if __name__ == '__main__':
    main()
