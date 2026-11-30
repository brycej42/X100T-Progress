# SPDX-License-Identifier: GPL-2.0-or-later
"""M42: the X100T film compatibility tables, read from the firmware and evaluated by a model of stock's evaluator.

Structure comes from the reader's own call (0x8a1dd4 -> evaluator 0x8b5aec): the instructions that load the input
count, row count, column count and header count are decoded, not assumed. The evaluator model follows the X70
evaluator's readable decomp (0x8b7258, read from the private upstream repository checkout's arm_corpus output, read only); its X100T
counterpart's mnemonic similarity is recorded. Lookup: find the column at or after the header whose key equals the
candidate film; for each rule row, a cell other than 0x7ffffffe replaces the film when every earlier input matches
the row's header cells (0x7ffffffe matches anything); otherwise the film is unchanged. Offline; no camera.

Usage: python reports/m42_tools/compatibility.py"""
import difflib
import json
import re
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'reports/m41_tools')]
import x100t_fact_package as F  # noqa: E402

OUT = DEV / 'reports/m42-prov/compatibility.json'
READER, EVALUATOR, X70_READER, X70_EVALUATOR = 0x8a1dd4, 0x8b5aec, 0x8a22d0, 0x8b7258
ANY = 0x7ffffffe
FILMS = {0: 'PROVIA', 1: 'ASTIA', 3: 'Velvia', 5: 'SEPIA', 7: 'MONOCHROME', 8: 'MONOCHROME+R', 9: 'MONOCHROME+Ye',
         10: 'MONOCHROME+G', 11: 'PRO Neg. Std', 12: 'PRO Neg. Hi', 13: 'CLASSIC CHROME'}  # src/x100t_dev/recipe_editor.py


def call_shape(u, reader):
    """Decode the reader: the input offsets it gathers, then the stacked arguments and r1 before the evaluator call."""
    ins, a = [], reader
    while True:
        m, op = F.text(u, a)
        ins.append((a, m, op))
        if m == 'bl':
            break
        a += 4
    offsets = [int(re.search(r'#(0x[0-9a-f]+|\d+)\]', op)[1], 0) if '#' in op else 0
               for _, m, op in ins if m == 'ldr' and op.startswith('r3, [r0')]
    stacked, last = {}, None
    for _, m, op in ins:
        if m == 'mov' and op.startswith('r3, #'):
            last = int(op.split('#')[1], 0)
        if m == 'str' and op.startswith('r3, [sp') and last is not None:
            slot = re.search(r'#(0x[0-9a-f]+|\d+)\]', op)
            stacked[int(slot[1], 0) if slot else 0] = last
    count = next(int(op.split('#')[1], 0) for _, m, op in ins if m == 'mov' and op.startswith('r1, #'))
    return dict(input_offsets=[hex(o) for o in offsets], inputs=count, rows=stacked[0], columns=stacked[4],
                header=stacked[8], evaluator=ins[-1][2])


def evaluate(values, keys, rules, rows, columns, header):
    film = values[header]
    for column in range(header, columns):
        if keys[column] == film:
            break
    else:
        return film
    for row in range(rows):
        cell = rules[row * columns + column]
        if cell == ANY:
            continue
        if len(values) == 1 or all(rules[row * columns + c] in (values[c], ANY) for c in range(len(values) - 1)):
            return cell
    return film


def main():
    image, u = F.units('x100t-111', ('resident', 'resident-module'))
    x70_image, x = F.units('x70-110', ('resident', 'resident-module'))
    shape, x70_shape = call_shape(u, READER), call_shape(x, X70_READER)
    keys = list(struct.unpack('<%dI' % shape['columns'], image.read(F.KEYS, 4 * shape['columns'])))
    rules = list(struct.unpack('<%dI' % (shape['rows'] * shape['columns']), image.read(F.RULES, 4 * shape['rows'] * shape['columns'])))
    following = list(struct.unpack('<4I', image.read(F.RULES + 4 * len(rules), 16)))
    conditions = [rules[r * shape['columns']: r * shape['columns'] + shape['header']] for r in range(shape['rows'])]
    added, cards = list(range(14, 24)), [200, 215]
    # src/x100t_dev/film_menu.py FilmMenu.compatibility: added films become extra key columns, each with a copy of the
    # last rule cell; card films are not added.
    ext_keys = keys + added
    ext_rules = rules + [rules[-1]] * len(added)
    table = []
    for film in sorted(FILMS) + added + cards:
        row = dict(film=film, name=FILMS.get(film, 'added' if film in added else 'card'))
        for label, k, r, cols in (('stock', keys, rules, shape['columns']), ('installed', ext_keys, ext_rules, shape['columns'] + len(added))):
            row[label + '_under_condition'] = evaluate(conditions[0] + [film], k, r, 1, cols, shape['header'])
            row[label + '_otherwise'] = evaluate([0, 0, film], k, r, 1, cols, shape['header'])
        table.append(row)
    out = dict(
        reader=hex(READER), shape=shape, x70_reader=hex(X70_READER), x70_shape=x70_shape,
        evaluator_mnemonic_similarity=round(difflib.SequenceMatcher(None, F.body(u, EVALUATOR), F.body(x, X70_EVALUATOR), autojunk=False).ratio(), 3),
        keys=keys, header_keys=keys[:shape['header']], film_keys=keys[shape['header']:],
        rules=rules, rules_bytes=4 * len(rules), words_after_rules=following, conditions=conditions,
        meaning='when input 0 == %d and input 1 == %d, every keyed film becomes %d (PROVIA); otherwise unchanged'
                % (conditions[0][0], conditions[0][1], rules[shape['header']]),
        inputs_identified=False,
        inputs_note='inputs are words at the listed offsets of the record the caller passes (callers 0x1085484 with '
                    '0x152f474, and 0x10882e8); the X70 decomp names the same-shaped record offsets continuous_mode (+0) '
                    'and film_simulation (+0x18). +0 and +0x90 are not identified on the X100T',
        films=table)
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ('shape', 'x70_shape', 'evaluator_mnemonic_similarity', 'conditions', 'meaning', 'rules_bytes')}))


if __name__ == '__main__':
    main()
