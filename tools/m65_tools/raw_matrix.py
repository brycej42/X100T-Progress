# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 RAW CONVERSION matrix (X100T_M65_RAW_CONVERSION.md), experimental emulator (build 4) with the mod replayed by
experimental/m63_loader/run.py from an install plan. Emulator only; no camera.

    python reports/m65_tools/raw_matrix.py steps QUAL_DIR         # writes NAME-steps.txt per run and runs.txt
    python reports/m65_tools/raw_matrix.py check QUAL_DIR OUT.json

Every run shoots FINE+RAW on the reference film scene (test_chart.film_scene, scale 0.67, as a 24-bit BMP picture).
  shot-F   film F set in SHOOTING MENU > FILM SIMULATION, a shot, then RAW CONVERSION AS SHOT (no change, Q):
           DSCF0001.JPG is the camera's own rendering of F; DSCF0002.JPG the AS SHOT development
  conv-F   PROVIA set, a shot, then RAW CONVERSION > FILM SIMULATION > F, MENU/OK, Q: DSCF0002.JPG
  cancel   PROVIA shot; picker moved to ETERNA, BACK (the picker's cancel), then Q: the committed film stays PROVIA
  back     PROVIA shot; ETERNA committed, BACK out of RAW CONVERSION (no development), shooting film checked
  power    PROVIA shot; ETERNA conversion; power cycle (PO); ETERNA conversion of the same RAF again
Checks: the picker's screen at F; the committed code (0x100 | F); one commit and one development per conversion
(x100t_fx_raw words 16-19, 21 for AS SHOT); the developed film at 0x1926898 + 0x7cc; the JPEG pixel-identical to the
camera's F shot, with the shot's MakerNote FilmMode; the RAF unchanged by conversion; the shooting film (0xca278c) unchanged."""
import hashlib
import json
import sys
from pathlib import Path

FILMS = {14: 'ETERNA', 15: 'CLASSIC NEG.', 16: 'ETERNA BLEACH BYPASS', 17: 'NOSTALGIC NEG.', 18: 'REALA ACE',
         20: 'ACROS', 21: 'ACROS+Ye', 22: 'ACROS+R', 23: 'ACROS+G'}
RAW_ORDER = [14, 15, 16, 17, 18, 20, 21, 22, 23]           # fx_menu.RAW_FILMS: keys 11 + index
SHOOTING_ORDER = [0, 3, 1, 13, 12, 11, 14, 15, 16, 17, 18, 20, 21, 22, 23, 7, 9, 8, 10, 5]
STOCK_KEYS = 11
TAG_ANSWERS = 5     # stock maps the shot's MakerNote FilmMode five times from playback to development (every film, m65-b-shot-*)
D, OK, BACK, Q = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button', 'P:quick_menu_button::4'
PEEKS = ['PEEK:0xcbf34c:0x40', 'PEEK:0x5f17a0:0x60', 'PEEK:0xca278c:4', 'PEEK:0x1927064:4']
FINE_RAW = [OK, D, D, D, OK, D, D, OK]                     # SHOOTING MENU 1 > IMAGE QUALITY > FINE+RAW


def shooting(film):
    """FINE+RAW, then FILM SIMULATION (two rows below IMAGE QUALITY) set to film, out of the menu."""
    steps = list(FINE_RAW)
    if film:
        steps += [D, D, OK] + [D] * SHOOTING_ORDER.index(film) + [OK]
    return steps + [BACK]


def open_conversion():
    return ['SHOT', 'P:playback_button'] + PEEKS + [OK, OK, 'R:200']


def pick(film):
    """From RAW CONVERSION's first row: FILM SIMULATION (row 2), the film's picker position, the screen, MENU/OK."""
    return [D, D, OK] + [D] * (STOCK_KEYS + RAW_ORDER.index(film)) + PEEKS


def develop():
    return [Q, 'R:50', OK + '::4', 'R:300'] + PEEKS


def runs():
    out = {}
    for film in RAW_ORDER:
        out[f'm65-b-shot-{film}'] = shooting(film) + open_conversion() + develop() + ['SAVE']
        out[f'm65-b-conv-{film}'] = shooting(0) + open_conversion() + pick(film) + [OK] + PEEKS + develop() + ['SAVE']
    out['m65-b-cancel'] = shooting(0) + open_conversion() + pick(14) + [BACK] + PEEKS + develop() + ['SAVE']
    out['m65-b-back'] = shooting(0) + open_conversion() + pick(14) + [OK] + PEEKS + [BACK, 'R:100'] + PEEKS + [BACK, BACK, 'R:100'] + PEEKS + ['SAVE']
    out['m65-b-power'] = (shooting(0) + open_conversion() + pick(14) + [OK] + develop() + ['SAVE', 'PO', 'R:200', 'P:playback_button',
                          'P:selector.left::4'] + PEEKS + [OK, OK, 'R:200'] + pick(14) + [OK] + develop() + ['SAVE'])
    return out


def words(hexbytes):
    b = bytes.fromhex(hexbytes)
    return [int.from_bytes(b[i:i + 4], 'little') for i in range(0, len(b), 4)]


def film_mode(path):
    """MakerNote FilmMode (0x1401) of a JPEG: an added film's is 0xf100 + film - 14 (x100t_film_processing.c)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
    from x100t_dev.metadata_audit import maker_note
    return int.from_bytes(bytes.fromhex(maker_note(Path(path).read_bytes())['0x1401'][2]), 'little')


def pixels(path):
    from PIL import Image
    import numpy as np
    return np.asarray(Image.open(path).convert('RGB'))


def check(qual, out):
    import numpy as np
    results, ok = {}, True
    shots = {}
    for film in RAW_ORDER:
        r = json.loads((qual / f'm65-b-shot-{film}' / 'report.json').read_text())
        files = {f['path'].rsplit('/', 1)[1]: f for f in r['saves'][-1]['files']}
        save = qual / f'm65-b-shot-{film}' / 'save0'
        shot, asshot = pixels(save / 'DSCF0001.JPG'), pixels(save / 'DSCF0002.JPG')
        shots[film] = shot
        peeks = [p for p in r['peeks'] if p['address'] == '0x5f17a0']
        dev = [p for p in r['peeks'] if p['address'] == '0x1927064']
        block = [p for p in r['peeks'] if p['address'] == '0xcbf34c']
        res = dict(error=r.get('error'), shot_film=words([p for p in r['peeks'] if p['address'] == '0xca278c'][-1]['bytes'])[0],
                   asshot_code=hex(words(block[-1]['bytes'])[2]), developed=words(dev[-1]['bytes'])[0],
                   raw_words=words(peeks[-1]['bytes'])[16:22], files={k: v['sha256'][:16] for k, v in files.items()},
                   asshot_identical=bool((shot == asshot).all()),
                   film_mode=[hex(film_mode(save / 'DSCF0001.JPG')), hex(film_mode(save / 'DSCF0002.JPG'))])
        res['pass'] = (res['error'] is None and res['shot_film'] == film and res['asshot_code'] == hex(0x100 | film)
                       and res['developed'] == film and res['raw_words'][2] == 1 and res['raw_words'][5] == TAG_ANSWERS
                       and res['asshot_identical'] and res['film_mode'] == [hex(0xf100 + film - 14)] * 2)
        results[f'shot-{film}'] = res
        ok &= res['pass']
    raf = None
    for film in RAW_ORDER:
        name = f'm65-b-conv-{film}'
        r = json.loads((qual / name / 'report.json').read_text())
        files = {f['path'].rsplit('/', 1)[1]: f for f in r['saves'][-1]['files']}
        conv = pixels(qual / name / 'save0' / 'DSCF0002.JPG')
        raw = [words(p['bytes']) for p in r['peeks'] if p['address'] == '0x5f17a0']
        block = [words(p['bytes']) for p in r['peeks'] if p['address'] == '0xcbf34c']
        dev = [words(p['bytes'])[0] for p in r['peeks'] if p['address'] == '0x1927064']
        shoot = [words(p['bytes'])[0] for p in r['peeks'] if p['address'] == '0xca278c']
        others = {f: bool((conv == s).all()) for f, s in shots.items()}
        res = dict(error=r.get('error'), committed=hex(block[-1][2]), mono_code=block[-1][7], developed=dev[-1],
                   raw_words=raw[-1][16:22], shooting_film=sorted(set(shoot)), raf=files['DSCF0001.RAF']['sha256'],
                   identical_to_shot=others[film], identical_to_other_shots=[f for f, v in others.items() if v and f != film],
                   film_mode=hex(film_mode(qual / name / 'save0' / 'DSCF0002.JPG')))
        raf = raf or res['raf']
        res['pass'] = (res['error'] is None and res['committed'] == hex(0x100 | film) and res['developed'] == film
                       and res['raw_words'][0] == 1 and res['raw_words'][1] == 11 + RAW_ORDER.index(film)
                       and res['raw_words'][2] == 1 and res['raw_words'][3] == film and res['shooting_film'] == [0]
                       and res['raf'] == raf and res['identical_to_shot'] and res['film_mode'] == hex(0xf100 + film - 14))
        results[f'conv-{film}'] = res
        ok &= res['pass']
    provia = pixels(qual / 'm65-b-conv-14' / 'save0' / 'DSCF0001.JPG')        # the camera's PROVIA shot
    for name, want in (('cancel', 'PROVIA development'), ('back', 'no development'), ('power', 'ETERNA twice')):
        run = qual / f'm65-b-{name}'
        if not (run / 'report.json').exists():
            results[name] = dict(error='not run'); results[name]['pass'] = False
            ok = False
            continue
        r = json.loads((run / 'report.json').read_text())
        raw = [words(p['bytes']) for p in r['peeks'] if p['address'] == '0x5f17a0']
        block = [words(p['bytes']) for p in r['peeks'] if p['address'] == '0xcbf34c']
        shoot = sorted({words(p['bytes'])[0] for p in r['peeks'] if p['address'] == '0xca278c'})
        saves = [{f['path'].rsplit('/', 1)[1]: f for f in save['files']} for save in r['saves']]
        res = dict(error=r.get('error'), codes=[hex(b[2]) for b in block], commits=raw[-1][16], developments=raw[-1][18],
                   shooting_film=shoot, files=[sorted(save) for save in saves], want=want)
        if name == 'cancel':
            res['identical_to_provia'] = bool((pixels(run / 'save0' / 'DSCF0002.JPG') == provia).all())
            res['pass'] = (res['error'] is None and set(res['codes']) == {'0x0'} and res['commits'] == 0 and res['developments'] == 0
                           and res['identical_to_provia'] and shoot == [0])
        elif name == 'back':
            res['pass'] = (res['error'] is None and res['codes'][-1] == '0x10e' and res['commits'] == 1 and res['developments'] == 0
                           and res['files'] == [['DSCF0001.JPG', 'DSCF0001.RAF']] and shoot == [0])
        else:
            last = saves[-1]
            second = pixels(run / 'save1' / 'DSCF0003.JPG') if (run / 'save1' / 'DSCF0003.JPG').exists() else None
            res['second_identical_to_eterna_shot'] = bool(second is not None and (second == shots[14]).all())
            res['raf_after_power'] = last.get('DSCF0001.RAF', {}).get('sha256') == raf
            res['pass'] = (res['error'] is None and res['commits'] == 1 and res['developments'] == 1 and res['second_identical_to_eterna_shot']
                           and res['raf_after_power'] and shoot == [0])
        results[name] = res
        ok &= res['pass']
    summary = dict(passed=sum(1 for v in results.values() if v['pass']), total=len(results), ok=bool(ok), raf=raf)
    out.write_text(json.dumps(dict(summary=summary, results=results), indent=1, default=str) + '\n')
    print(json.dumps(summary))


def main():
    mode, qual = sys.argv[1], Path(sys.argv[2])
    if mode == 'steps':
        names = []
        for name, steps in runs().items():
            (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
            names.append(name)
        (qual / 'raw-matrix-runs.txt').write_text('\n'.join(names) + '\n')
        print(len(names), 'runs')
    elif mode == 'check':
        check(qual, Path(sys.argv[3]))


if __name__ == '__main__':
    main()
