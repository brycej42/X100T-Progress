# SPDX-License-Identifier: GPL-2.0-or-later
"""M82: the (M82 text, M81 text) hunks of mod/x100t_fx_recipes.c for tests/test_m38_gates.py, from the sealed M81 file
(records/m81-end hash 3f084d50…, copy m59-experimental/m82/x100t_fx_recipes.pre-m82.c). Each hunk is widened by whole
lines until its M82 text occurs once in the current file and its M81 text once in the M81 file.

    python reports/m82_tools/hunks.py"""
import difflib
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OLD = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m82/x100t_fx_recipes.pre-m82.c')


def hunks():
    old = OLD.read_text().splitlines(keepends=True)
    new = (DEV / 'mod/x100t_fx_recipes.c').read_text().splitlines(keepends=True)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        before = after = 1
        while True:
            a, b = ''.join(old[i1 - before:i2 + after]), ''.join(new[j1 - before:j2 + after])
            if ''.join(new).count(b) == 1 and ''.join(old).count(a) == 1:
                out.append((b, a))
                break
            before += 1
            after += 1
    return out


if __name__ == '__main__':
    for b, a in hunks():
        print('    (%r,\n     %r),' % (b, a))
