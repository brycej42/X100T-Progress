# SPDX-License-Identifier: GPL-2.0-or-later
"""M47: right edges of the new value labels on their pages (read only). Rows: HALATION EFFECT page 168/216/264;
FILM EFFECTS page (five rows) 120/168/216/264/312. Bands of 28 rows; columns end at 656, left of the selection arrow. Writes reports/m47-prov/alignment.json."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports/m46_tools'))
from text_extent import runs  # noqa: E402

R = DEV / 'reports/custom-run'
CASES = [('m47-final-persist-b', 13, 168, 'ULTRA'), ('m47-final-persist-b', 13, 216, 'NEUTRAL'),
         ('m47-final-persist-b', 13, 264, 'MEDIUM'), ('m47-final-persist-b', 6, 312, '-2'),
         ('m47-final-persist-b', 6, 264, 'WEAK'), ('m47-final-recipe-c2', 68, 264, 'REALISTIC'),
         ('m47-final-recipe-c2', 68, 168, 'MEDIUM'), ('m47-final-recipe-c2', 68, 216, 'RED'),
         ('m47-final-recipe-c2', 61, 312, '0'), ('m47-final-recipe-c2', 61, 216, 'STRONG')]


def main():
    out = []
    for run, panel, y, label in CASES:
        found = [r for r in runs(R / run / f'drive-{panel:02d}-panel.png', y - 14, y + 14, 440, 656, minimum=25) if r['left'] > 440]
        out.append(dict(run=run, panel=panel, row=y, label=label, right=found[-1]['right'] if found else None))
        print(out[-1])
    (DEV / 'reports/m47-prov/alignment.json').write_text(json.dumps(dict(stock_edge=651, values=out), indent=1))


if __name__ == '__main__':
    main()
