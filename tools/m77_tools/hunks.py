# SPDX-License-Identifier: GPL-2.0-or-later
"""M77 recipe hunks (naming at creation, X100T_M77_RECIPE_INTEGRATION.md): the smallest whole-line replacements that turn mod/x100t_fx_recipes.c back into M76's copy
(reports/m77-prov/pre-change/x100t_fx_recipes.c.m76, as sealed in records/m76-end), each unique in the current file, for test_m38_gates' M37 pin.
Writes reports/m77-prov/m77-recipe-hunks.py.txt. Usage: python reports/m77_tools/hunks.py"""
import difflib
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]


def main():
    old = (DEV / 'reports/m77-prov/pre-change/x100t_fx_recipes.c.m76').read_text().splitlines(keepends=True)
    new = (DEV / 'mod/x100t_fx_recipes.c').read_text().splitlines(keepends=True)
    current = ''.join(new)
    hunks = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        a, b = i1, j1
        n_end, o_end = j2, i2
        # Grow with context until the new text is unique and non-empty.
        while True:
            text = ''.join(new[b:n_end])
            if text and current.count(text) == 1:
                break
            if b > 0 and a > 0:
                a, b = a - 1, b - 1
            else:
                n_end, o_end = n_end + 1, o_end + 1
        hunks.append((''.join(new[b:n_end]), ''.join(old[a:o_end])))
    back = current
    for m66, m65 in hunks:
        assert back.count(m66) == 1, m66[:80]
        back = back.replace(m66, m65)
    assert back == ''.join(old)
    body = 'M77_RECIPE_HUNKS = (\n' + ''.join(f'    ({m66!r},\n     {m65!r}),\n' for m66, m65 in hunks) + ')\n'
    (DEV / 'reports/m77-prov/m77-recipe-hunks.py.txt').write_text(body)
    print(len(hunks), 'hunks')


if __name__ == '__main__':
    main()
