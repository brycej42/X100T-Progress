# SPDX-License-Identifier: GPL-2.0-or-later
"""M78: summarize the duplicate-name runs (reports/m78_tools/runs.py group names) with M77's reader
(reports/m77_tools/name_check.py): the text-entry words at each peek and the card's RECIPES files after the run,
against the card the run started from (rename.json, or duplicate.json for the -dup runs). Read only.

    python reports/m78_tools/name_check.py QUAL OUT.json NAME..."""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m77_tools import name_check as m77  # noqa: E402

CARDS = {False: DEV / 'reports/m76-prov/cards/rename.json', True: DEV / 'reports/m78-prov/cards/duplicate.json'}


def main(qual, out, names):
    qual, result = Path(qual), {}
    for n in names:
        card = json.loads(CARDS['-dup' in n].read_text())
        start = {Path(k).name: v for k, v in card.items() if 'RECIPES' in k.upper()}
        run = qual / n
        rep = json.loads((run / 'report.json').read_text())
        peeks = [m77.text_words(p['bytes']) for p in rep.get('peeks', []) if p['address'].lower() == '0x5f1a00']
        files = m77.card_files(run) or {}
        result[n] = dict(error=rep.get('error'), peeks=peeks,
                         added={k: v for k, v in files.items() if k not in start},
                         changed={k: v for k, v in files.items() if k in start and v != start[k]},
                         missing=sorted(k for k in start if k not in files), files=sorted(files))
    Path(out).write_text(json.dumps(result, indent=1) + '\n')
    for n, r in result.items():
        last = r['peeks'][-1] if r['peeks'] else {}
        print(n, 'err', r['error'], '| last', {k: last.get(k) for k in ('refused', 'position', 'status', 'renames', 'saves', 'text')},
              '| added', list(r['added']), '| changed', list(r['changed']), '| missing', r['missing'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
