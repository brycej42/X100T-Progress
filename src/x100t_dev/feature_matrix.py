# SPDX-License-Identifier: GPL-2.0-or-later
"""Inventory every FujiMod module against X100T symbols. Located does not mean verified."""
import json
from pathlib import Path
import re

from .stock_image import ROOT

MODS = ROOT / 'decomp/mods'
LIB = MODS / 'lib'
FACTS = ROOT / 'firmware/x100t/1.11/facts.json'
OUTPUT = ROOT / '.tools/x100t-dev/reports/feature-matrix.json'
HOOK = re.compile(r'X70_HOOK_\w+\(\s*(\w+)(?:\s*,\s*(\w+))?')


def sources(directory):
    return [p for p in directory.glob('*') if p.suffix in ('.c', '.S', '.h') and p.is_file()]


def hooked(directory):
    names = set()
    for path in sources(directory):
        for first, second in HOOK.findall(path.read_text(encoding='utf8', errors='replace')):
            names.add(first)
            if second and not second.isdigit():
                names.add(second)
    return {name for name in names if not name.startswith(('0x', 'X70'))}


def libraries(manifest):
    return manifest.get('libraries') or manifest.get('libs') or manifest.get('uses') or []


def closure(names):
    seen, queue = [], list(names)
    while queue:
        name = queue.pop()
        if name in seen:
            continue
        seen.append(name)
        path = LIB / name / 'lib.json'
        if path.exists():
            queue += libraries(json.loads(path.read_text(encoding='utf8')))
    return seen


def main():
    selection = json.loads((MODS / 'fujimod.json').read_text(encoding='utf8'))
    facts = json.loads(FACTS.read_text())['facts']
    symbols = set(facts['mod_symbols']['value']['symbols'])
    rows = []
    for mod in selection['mods']:
        manifest = json.loads((MODS / mod / 'mod.json').read_text(encoding='utf8'))
        libs = closure(libraries(manifest))
        needed = hooked(MODS / mod)
        for lib in libs:
            if (LIB / lib).is_dir():
                needed |= hooked(LIB / lib)
        located = sorted(needed & symbols)
        rows.append(dict(mod=mod, description=manifest.get('description') or manifest.get('summary'), libraries=len(libs),
                         bodies=manifest.get('bodies') or manifest.get('targets') or manifest.get('firmwares'),
                         hook_names=len(needed), located=len(located), unlocated=sorted(needed - symbols)))
        print(mod, len(libs), len(needed), len(located))
    OUTPUT.write_text(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main()
