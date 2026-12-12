# SPDX-License-Identifier: GPL-2.0-or-later
"""M77: summarize naming runs: the text-entry words at each peek (refused, position, status, renames, saves, length,
text) and the card's RECIPES files after the run, compared with the card the run started from. Read only.

    python reports/m77_tools/name_check.py QUAL OUT.json NAME..."""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
CARD = json.loads((DEV / 'reports/m76-prov/cards/rename.json').read_text())
WORDS = dict(length=9, inserts=14, commits=16, refused=17, position=19, status=20, renames=21, saves=22)   # x100t_text_entry.h


def text_words(hexbytes):
    b = bytes.fromhex(hexbytes)
    w = struct.unpack('<64I', b[:256])
    out = {k: (w[i] if k != 'status' else struct.unpack('<i', struct.pack('<I', w[i]))[0]) for k, i in WORDS.items()}
    out['text'] = b[32 * 4:32 * 4 + 64].split(b'\0')[0].decode('ascii', 'replace')
    return out


def card_files(run):
    saves = sorted(p for p in run.iterdir() if p.is_dir() and p.name.startswith('save'))
    if not saves:
        return None
    last, files = saves[-1], {}
    for p in sorted(last.rglob('*')):
        if p.is_file() and p.suffix.upper() == '.JSN' and p.name.upper() != 'SETTINGS.JSN':
            files[p.name] = p.read_text(errors='replace')
    return files


def main(qual, out, names):
    qual, result = Path(qual), {}
    start = {Path(k).name: v for k, v in CARD.items() if 'RECIPES' in k.upper()}
    for n in names:
        run = qual / n
        rep = json.loads((run / 'report.json').read_text())
        peeks = [text_words(p['bytes']) for p in rep.get('peeks', []) if p['address'].lower() == '0x5f1a00']
        files = card_files(run) or {}
        result[n] = dict(error=rep.get('error'), peeks=peeks,
                         added={k: v for k, v in files.items() if k not in start},
                         changed=sorted(k for k, v in files.items() if k in start and v != start[k]),
                         missing=sorted(k for k in start if k not in files), files=sorted(files))
    Path(out).write_text(json.dumps(result, indent=1) + '\n')
    for n, r in result.items():
        last = r['peeks'][-1] if r['peeks'] else {}
        print(n, 'err', r['error'], '| last', {k: last.get(k) for k in ('refused', 'position', 'status', 'saves', 'text')},
              '| added', list(r['added']), '| changed', r['changed'], '| missing', r['missing'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
