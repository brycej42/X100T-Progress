# SPDX-License-Identifier: GPL-2.0-or-later
"""M83: the (M83 text, M82 text) hunks of mod/x100t_fx_recipes.c for tests/test_m38_gates.py, from the sealed M82 file
(records/m82-end, copy m59-experimental/m83/pre-m83/x100t_fx_recipes.c). Each hunk is widened by whole
lines until its M83 text occurs once in the current file and its M82 text once in the M82 file.

    python reports/m83_tools/hunks.py"""
import difflib
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OLD = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m83/pre-m83/x100t_fx_recipes.c')


def hunks():
    old = OLD.read_text().splitlines(keepends=True)
    new = (DEV / 'mod/x100t_fx_recipes.c').read_text().splitlines(keepends=True)
    out = []
    # changes closer than four lines are one hunk, so widened hunks never overlap when undone in order
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        if ops and i1 - ops[-1][1] < 4 and j1 - ops[-1][3] < 4:
            ops[-1] = (ops[-1][0], i2, ops[-1][2], j2)
        else:
            ops.append((i1, i2, j1, j2))
    for i1, i2, j1, j2 in ops:
        before = after = 1
        while True:
            a, b = ''.join(old[i1 - before:i2 + after]), ''.join(new[j1 - before:j2 + after])
            if ''.join(new).count(b) == 1 and ''.join(old).count(a) == 1:
                out.append((b, a))
                break
            before += 1
            after += 1
    return out


def check(pairs):
    """The pairs undone in order give the M82 file back."""
    text = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    for b, a in pairs:
        assert text.count(b) == 1, b[:80]
        text = text.replace(b, a)
    assert text == OLD.read_text()


if __name__ == '__main__':
    check(hunks())
    for b, a in hunks():
        print('    (%r,\n     %r),' % (b, a))
