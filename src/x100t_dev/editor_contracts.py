# SPDX-License-Identifier: GPL-2.0-or-later
"""Inventory the film editor's interface needs against what X100T has located. Static only."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MODS = ROOT / 'decomp/mods'
OUTPUT = ROOT / '.tools/x100t-dev/reports/qfn/editor-contracts.json'
HOOK = re.compile(r'X70_(HOOK_CALL|HOOK_BL|HOOK_WORD|HOOK_INSN|OVERRIDE)\(([^;]*?)\);', re.S)


def names(directory):
    found = {}
    for path in sorted(directory.rglob('*.c')):
        if 'tests' in path.parts or 'out' in path.parts:
            continue
        text = path.read_text(errors='replace')
        for kind, args in HOOK.findall(text):
            first = args.split(',')[0]
            match = re.search(r'&(\w+)', first)
            name = match[1] if match else first.strip()
            found.setdefault(name, []).append(dict(kind=kind, file=str(path.relative_to(MODS))))
    return found


def inventory():
    symbols = json.loads((ROOT / 'firmware/x100t/1.11/facts.json').read_text())['facts']['mod_symbols']['value']['symbols']
    result = {}
    for name in ('film-editor', 'lib/menu', 'lib/resources', 'lib/films'):
        directory = MODS / name
        if not directory.exists():
            result[name] = dict(missing_directory=True)
            continue
        hooks = names(directory)
        known = sorted(n for n in hooks if n in symbols)
        unknown = sorted(n for n in hooks if n not in symbols)
        result[name] = dict(sites=len(hooks), located=len(known), unlocated=len(unknown), unlocated_names=unknown[:40])
    return result


def main():
    result = inventory()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=1))
    for name, row in result.items():
        print(name, {k: v for k, v in row.items() if k != 'unlocated_names'}, row.get('unlocated_names', [])[:10])


if __name__ == '__main__':
    main()
