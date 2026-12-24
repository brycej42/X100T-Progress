# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 1: the evidence-classification check every report must pass before it is published or sealed
(X100T_M87_SEAL.md). M85's first seal had to be withdrawn because six reports used labels outside the approved set.

Approved classes (exactly): VERIFIED, PARTIAL, HOST-ONLY, DEVELOPMENT-ONLY, BLOCKED, DEFERRED, UNEXERCISED. A class may
carry a qualifier in parentheses: "VERIFIED (emulator)", "BLOCKED (B-27)".

Checked:
  * the Class cell of every answer-table row (| N | question | class | answer |) must be an approved class, optionally
    followed by one parenthesized qualifier;
  * anywhere in the text, a known non-approved label (EMULATOR-VERIFIED, EMULATOR-OBSERVED, EXPERIMENTAL-RUNTIME,
    UNMEASURED, NOT IMPLEMENTED, NO CLAIM, NOT ADOPTED, NOT VERIFIED, NOT EXERCISED, OBSERVED) is refused, and so is
    any other upper-case hyphenated label that is neither approved nor a stock or menu string (STOCK_TERMS).

    python reports/m87_tools/classifications.py FILE ...    (exit 1 and one line per problem when any file fails)"""
import re
import sys
from pathlib import Path

APPROVED = ('VERIFIED', 'PARTIAL', 'HOST-ONLY', 'DEVELOPMENT-ONLY', 'BLOCKED', 'DEFERRED', 'UNEXERCISED')
REFUSED = ('EMULATOR-VERIFIED', 'EMULATOR-OBSERVED', 'EXPERIMENTAL-RUNTIME', 'UNMEASURED', 'NOT IMPLEMENTED', 'NO CLAIM',
           'NOT ADOPTED', 'NOT VERIFIED', 'NOT EXERCISED', 'OBSERVED')
# upper-case hyphenated words that are camera, menu or report strings, not evidence classes
STOCK_TERMS = {'NO-GO', 'SEMI-TRANSPARENT', 'RAW+JPEG', 'ACROS-R', 'ACROS-G', 'ACROS-YE', 'MONOCHROME-R', 'AF-S', 'AF-C',
               'AE-L', 'AF-L', 'AE-BKT', 'DR-BKT', 'WB-BKT', 'ISO-BKT', 'DR-AUTO', 'ON-OFF', 'SEPIA-TONE', 'FILM-SIM',
               'PRO-NEG', 'PRO-NEG-HI', 'PRO-NEG-STD', 'ETERNA-BLEACH', 'ULTRA-FINE', 'NOISE-REDUCTION', 'OFF-ON'}
CLASS = re.compile(r'^(%s)(?: \([^()]*(?:\([^()]*\)[^()]*)*\))?$' % '|'.join(map(re.escape, APPROVED)))
ROW = re.compile(r'^\| *(\d+) *\|([^|]*)\|([^|]*)\|')
HYPHENATED = re.compile(r'(?<![\w`/-])([A-Z]{2,}(?:-[A-Z]{2,})+)(?![\w`/-])')


def check(text, name=''):
    problems = []
    lines = text.replace('\r\n', '\n').split('\n')
    header = None
    for i, line in enumerate(lines, 1):
        cells = [c.strip() for c in line.strip().strip('|').split('|')] if line.startswith('|') else None
        if cells and len(cells) >= 3 and cells[0] == '#' and cells[2].lower() == 'class':
            header = i
            continue
        if not line.startswith('|'):
            header = None
        m = ROW.match(line)
        if header and m and not CLASS.match(m.group(3).strip()):
            problems.append(f'{name}:{i}: class {m.group(3).strip()!r} is not an approved classification')
        prose = re.sub(r'`[^`]*`', '', line)            # a quoted label in a code span is not a classification
        for label in REFUSED:
            if re.search(r'(?<![A-Za-z-])%s(?![A-Za-z-])' % re.escape(label), prose):
                problems.append(f'{name}:{i}: non-approved label {label!r}')
        for word in HYPHENATED.findall(prose):
            if word not in APPROVED and word not in STOCK_TERMS and word not in REFUSED:
                problems.append(f'{name}:{i}: unknown upper-case label {word!r} (approved: {", ".join(APPROVED)})')
    return problems


def check_files(paths):
    problems = []
    for p in map(Path, paths):
        problems += check(p.read_text(encoding='utf-8'), p.name)
    return problems


def main(argv=None):
    problems = check_files(sys.argv[1:] if argv is None else argv)
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
