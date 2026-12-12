# SPDX-License-Identifier: GPL-2.0-or-later
"""M67 Track D: card film identity under AS SHOT (X100T_M67_CARD_FILM_IDENTITY.md). Experimental emulator (build 4), mod
replayed from the final install plan. Each run boots a card that holds the RAF M66 shot with card film 24 (slot 0,
BAR NEG: m66-a-shot-24, FilmMode 0xf10a) and a FUJIMOD/FILMS set that differs per case, as a card edited on a
computer between sessions. The emulated card cannot be changed mid-run, so each case is its own boot. Emulator only;
no camera.

    python reports/m67_tools/card_identity.py steps QUAL_DIR
    python reports/m67_tools/card_identity.py check QUAL_DIR OUT.json

Cases (RAW CONVERSION of DSCF0001.RAF, AS SHOT unless named):
  restored   the original set (200 BAR NEG, 201 SWAPPED, 203 SKIPS A SLOT)
  replaced   slot 200 holds SWAPPED's definition (a different film; also "a different card with the same slot")
  removed    no 200.JSN
  invalid    200.JSN is not a film definition
  duplicate  201 renamed BAR NEG, so two loaded films share a display name
  explicit   original set; FILM SIMULATION > card row 2 (SWAPPED, value 25) picked
Each run: the RAF is unchanged by the conversion; the committed or answered code and the developed film are read from
the mod's report words; the converted JPEG is compared with M66's renderings of each card film (m66-a-conv-24/25,
conversions of the same scene) and with the plain PROVIA development."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import D, OK, PEEKS, Q, film_mode, pixels, words  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
M60 = DEV.parents[2] / 'm59-experimental/m60'
SOURCE = M60 / 'qual66f/m66-a-shot-24/save0/DSCF0001.RAF'
FILMS = json.loads((DEV / 'reports/recipes/films.json').read_text())
RAW = 'PEEK:0x5f17a0:0x60'
STATS = PEEKS + [RAW]
# What each case develops (X100T_M67_CARD_FILM_IDENTITY.md): AS SHOT follows the RAF's slot, so a replaced slot gives
# the film that slot now holds (the RAF records the slot, not the film); an empty or unreadable slot leaves the tag
# unanswered and stock develops PROVIA (shown as PROVIA/STANDARD when FILM SIMULATION is opened; m67-d-removed-picker).
EXPECTED = {'restored': 24, 'replaced': 25, 'removed': 'provia', 'invalid': 'provia', 'duplicate': 24, 'explicit': 25}
CASES = ['restored', 'replaced', 'removed', 'invalid', 'duplicate', 'explicit']


def card(case):
    films = dict(FILMS)
    if case == 'replaced':
        films['FUJIMOD/FILMS/200.JSN'] = FILMS['FUJIMOD/FILMS/201.JSN']
    elif case == 'removed':
        del films['FUJIMOD/FILMS/200.JSN']
    elif case == 'invalid':
        films['FUJIMOD/FILMS/200.JSN'] = '{"name": "BAR NEG", "matrix": [1, 2'
    elif case == 'duplicate':
        other = json.loads(FILMS['FUJIMOD/FILMS/201.JSN'])
        other['name'] = 'BAR NEG'
        films['FUJIMOD/FILMS/201.JSN'] = json.dumps(other)
    return films


def steps(case):
    s = ['R:100', 'P:playback_button', 'R:50'] + STATS + [OK, OK, 'R:200'] + STATS
    if case == 'explicit':
        # The picker opens on the AS SHOT film (BAR NEG, card row 1; m67-d-probe), so SWAPPED (25) is one row down. A first
        # pass (m67-d-explicit-pass1) counted 21 rows from the top and developed ACROS+R FILTER.
        s += [D, D, OK, D] + STATS + [OK] + STATS
    return s + [Q, 'R:50', OK + '::4', 'R:300'] + STATS + ['SAVE']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(qual, out):
    ref = {v: pixels(M60 / f'qual66f/m66-a-conv-{v}/save0/DSCF0002.JPG') for v in (24, 25, 27)}
    provia = pixels(M60 / 'qual66f/m66-a-conv-14/save0/DSCF0001.JPG')     # the PROVIA shot of the same scene
    source = sha(SOURCE)
    results = {}
    for case in CASES:
        name = f'm67-d-{case}'
        r = json.loads((qual / name / 'report.json').read_text())
        get = lambda a: [words(p['bytes']) for p in r['peeks'] if p['address'] == a]
        save = qual / name / f"save{len(r.get('saves', [])) - 1}"
        raws, block = get('0x5f17a0'), get('0xcbf34c')
        res = dict(error=r.get('error'))
        jpgs = sorted(p.name for p in save.glob('*.JPG'))
        res['jpegs'] = jpgs
        res['raf_unchanged'] = sha(save / 'DSCF0001.RAF') == source
        res['code'] = hex(block[-1][2]) if block else None
        res['tags_answered'] = raws[-1][21] if raws else None
        res['commits'] = raws[-1][16] if raws else None
        res['developments'] = raws[-1][18] if raws else None
        res['last_developed'] = raws[-1][19] if raws else None
        if jpgs:
            conv = pixels(save / jpgs[-1])
            res['film_mode'] = hex(film_mode(save / jpgs[-1]))
            res['equal'] = [k for k, v in dict(ref, provia=provia).items() if v.shape == conv.shape and (v == conv).all()]
        results[case] = res
    out.write_text(json.dumps(results, indent=1, default=str) + '\n')
    for k, v in results.items():
        print(k, json.dumps(v, default=str))


def main():
    mode, qual = sys.argv[1], Path(sys.argv[2])
    if mode == 'steps':
        cards = qual / 'cards'
        cards.mkdir(exist_ok=True)
        for case in CASES:
            name = f'm67-d-{case}'
            path = cards / f'{case}.json'
            path.write_text(json.dumps(card(case)) + '\n')
            (qual / f'{name}-steps.txt').write_text(' '.join(steps(case)) + '\n')
            (qual / f'{name}-args.txt').write_text(f'--card-json {path.as_posix()} --card-file DCIM/100_FUJI/DSCF0001.RAF={SOURCE.as_posix()}\n')
        (qual / 'card-identity-runs.txt').write_text('\n'.join(f'm67-d-{c}' for c in CASES) + '\n')
        print(len(CASES), 'runs')
    else:
        check(qual, Path(sys.argv[3]))


if __name__ == '__main__':
    main()
