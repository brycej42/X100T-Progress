# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 card films in RAW CONVERSION (X100T_M66_CARD_FILM_RAW_CONVERSION.md), experimental emulator (build 4) with the mod
replayed by experimental/m63_loader/run.py from an install plan, the card holding reports/recipes/films.json (card films
200 BAR NEG, 201 SWAPPED, 203 SKIPS A SLOT: values 24, 25, 27) via --card-json. Emulator only; no camera.

    python reports/m66_tools/card_raw.py steps QUAL_DIR         # NAME-steps.txt per run, card-raw-runs.txt
    python reports/m66_tools/card_raw.py check QUAL_DIR OUT.json

Runs (FINE+RAW on the reference film scene, as M65's matrix):
  shot-V   card film V set in SHOOTING MENU > FILM SIMULATION (after the 20 built-in rows), a shot, then RAW CONVERSION
           AS SHOT, Q: DSCF0001.JPG is the camera's rendering of V. The shot's FilmMode (0xf10a + slot) names the card
           slot; while that slot holds a valid film AS SHOT develops it (x100t_raw_tag). A first pass on plan-a1
           (runs m66-a-shot-V-pass1) left it unresolved: stock's -1, developed as PROVIA.
  conv-V   PROVIA shot; RAW CONVERSION > FILM SIMULATION > V (after the 20 built-in rows), MENU/OK, Q: DSCF0002.JPG
  conv-14  the M65 ETERNA conversion on this build (built-in rows unchanged by the card table)
Checks: committed code 0x100 | V; one commit, one development of V; the JPEG pixel-identical to the camera's V shot and
different from the other card films' shots; RAF unchanged; shooting film 0 (PROVIA) afterwards; AS SHOT of a card shot
answers 0x100 | V (stock maps the FilmMode five times, M65), develops V once and is pixel-identical to the shot."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import (BACK, D, OK, PEEKS, Q, SHOOTING_ORDER, FINE_RAW, film_mode, pixels, words,   # noqa: E402
                                  open_conversion, develop)

CARDS = {24: 'BAR NEG', 25: 'SWAPPED', 27: 'SKIPS A SLOT'}
CARD_ORDER = [24, 25, 27]               # published after the built-in rows, in slot order (slot 2 is empty)
BUILTIN_ROWS = 20                       # shooting picker: 11 stock + 9 added (no film hidden); RAW picker: 11 + 9
PREFIX = 'm66-a'


def shooting(film):
    steps = list(FINE_RAW)
    if film:
        at = SHOOTING_ORDER.index(film) if film in SHOOTING_ORDER else BUILTIN_ROWS + CARD_ORDER.index(film)
        steps += [D, D, OK] + [D] * at + [OK]
    return steps + [BACK]


def pick(position):
    return [D, D, OK] + [D] * position + PEEKS


def runs():
    out = {}
    for film in CARD_ORDER:
        out[f'{PREFIX}-shot-{film}'] = shooting(film) + open_conversion() + develop() + ['SAVE']
        out[f'{PREFIX}-conv-{film}'] = (shooting(0) + open_conversion() + pick(BUILTIN_ROWS + CARD_ORDER.index(film)) + [OK] + PEEKS +
                                        develop() + ['SAVE'])
    out[f'{PREFIX}-conv-14'] = shooting(0) + open_conversion() + pick(11) + [OK] + PEEKS + develop() + ['SAVE']
    return out


def load(qual, name):
    r = json.loads((qual / name / 'report.json').read_text())
    get = lambda a: [words(p['bytes']) for p in r['peeks'] if p['address'] == a]
    files = {f['path'].rsplit('/', 1)[1]: f for f in r['saves'][-1]['files']} if r.get('saves') else {}
    return r, get, files


def check(qual, out):
    results, shots = {}, {}
    provia = None
    for film in CARD_ORDER + [14]:
        name = f'{PREFIX}-conv-{film}'
        r, get, files = load(qual, name)
        save = qual / name / 'save0'
        provia_shot = pixels(save / 'DSCF0001.JPG')
        provia = provia if provia is not None else provia_shot
        block, raw = get('0xcbf34c'), get('0x5f17a0')
        res = dict(error=r.get('error'), committed=hex(block[-1][2]), developed=get('0x1927064')[-1][0],
                   raw_words=raw[-1][16:22], shooting_film=sorted({w[0] for w in get('0xca278c')}),
                   raf=files.get('DSCF0001.RAF', {}).get('sha256'), film_mode=hex(film_mode(save / 'DSCF0002.JPG')),
                   provia_shot_equal=bool((provia_shot == provia).all()))
        results[name] = (res, pixels(save / 'DSCF0002.JPG'))
    for film in CARD_ORDER:
        name = f'{PREFIX}-shot-{film}'
        r, get, files = load(qual, name)
        save = qual / name / 'save0'
        shot, asshot = pixels(save / 'DSCF0001.JPG'), pixels(save / 'DSCF0002.JPG')
        shots[film] = shot
        block, raw = get('0xcbf34c'), get('0x5f17a0')
        res = dict(error=r.get('error'), shot_film=get('0xca278c')[-1][0], asshot_code=hex(block[-1][2]),
                   developed=get('0x1927064')[-1][0], raw_words=raw[-1][16:22],
                   film_mode=[hex(film_mode(save / 'DSCF0001.JPG')), hex(film_mode(save / 'DSCF0002.JPG'))],
                   asshot_equal_provia=bool((asshot == provia).all()), asshot_equal_shot=bool((asshot == shot).all()))
        res['pass'] = (res['error'] is None and res['shot_film'] == film and res['asshot_code'] == hex(0x100 | film)
                       and res['developed'] == film and res['raw_words'][2] == 1 and res['raw_words'][3] == film
                       and res['raw_words'][5] == 5 and res['film_mode'] == [hex(0xf100 + film - 14)] * 2
                       and res['asshot_equal_shot'] and not res['asshot_equal_provia'])
        results[name] = (res, None)
    final, ok, raf = {}, True, None
    for film in CARD_ORDER + [14]:
        name = f'{PREFIX}-conv-{film}'
        res, conv = results[name]
        raf = raf or res['raf']
        if film in CARDS:
            res['identical_to_shot'] = bool((conv == shots[film]).all())
            res['identical_to_other_cards'] = [f for f in CARD_ORDER if f != film and (conv == shots[f]).all()]
            res['pass'] = (res['error'] is None and res['committed'] == hex(0x100 | film) and res['developed'] == film
                           and res['raw_words'][0] == 1 and res['raw_words'][1] == film and res['raw_words'][2] == 1
                           and res['raw_words'][3] == film and res['shooting_film'] == [0] and res['raf'] == raf
                           and res['identical_to_shot'] and not res['identical_to_other_cards'] and res['provia_shot_equal']
                           and res['film_mode'] == hex(0xf100 + film - 14))
        else:
            ref = qual.parent / 'qual65' / 'm65-b-shot-14' / 'save0' / 'DSCF0001.JPG'
            res['identical_to_m65_eterna_shot'] = bool(ref.exists() and (conv == pixels(ref)).all())
            res['pass'] = (res['error'] is None and res['committed'] == '0x10e' and res['developed'] == 14
                           and res['raw_words'][1] == 11 and res['shooting_film'] == [0] and res['identical_to_m65_eterna_shot'])
        final[name] = res
        ok &= res['pass']
    for film in CARD_ORDER:
        name = f'{PREFIX}-shot-{film}'
        final[name] = results[name][0]
        ok &= final[name]['pass']
    summary = dict(passed=sum(1 for v in final.values() if v['pass']), total=len(final), ok=bool(ok), raf=raf)
    out.write_text(json.dumps(dict(summary=summary, results=final), indent=1, default=str) + '\n')
    print(json.dumps(summary))


def main():
    mode, qual = sys.argv[1], Path(sys.argv[2])
    if mode == 'steps':
        names = []
        for name, steps in runs().items():
            (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
            names.append(name)
        (qual / 'card-raw-runs.txt').write_text('\n'.join(names) + '\n')
        print(len(names), 'runs')
    else:
        check(qual, Path(sys.argv[3]))


if __name__ == '__main__':
    main()
