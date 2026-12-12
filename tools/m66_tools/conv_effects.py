# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 RAW CONVERSION effects (X100T_M66_RAW_CONVERSION_EFFECTS.md), experimental emulator (build 4) with the mod
replayed by experimental/m63_loader/run.py from an install plan. The card holds the films fixture (--card-json) and a
format 3 FUJIMOD/FXSETS.BIN (--card-file) whose current set carries the effect under test, so the settings are live
from boot. Emulator only; no camera.

    python reports/m66_tools/conv_effects.py steps QUAL_DIR        # FXSETS files, NAME-steps.txt, NAME-args.txt, runs list
    python reports/m66_tools/conv_effects.py check QUAL_DIR OUT.json

Runs (FINE+RAW PROVIA shot of the reference film scene, then RAW CONVERSION):
  grain   grain STRONG LARGE: the shot (armed as before) and an ETERNA conversion each get one pass; a second ETERNA
          conversion of the same RAF gets one more (single execution: one pass per conversion)
  mono    MONOCHROMATIC COLOR WC +5 MG -3 on PROVIA: the shot is not toned (color film); the ACROS conversion is toned
          (the developed film decides); the ETERNA conversion after it is pixel-identical to M66's plain ETERNA conversion
  stamp   DATE STAMP on: the shot is stamped; the ETERNA conversion is pixel-identical to the plain one (no stamp: its
          clock would be the conversion's)
  off     every effect off (the file present): the ETERNA conversion is pixel-identical to the plain one; a pass ran"""
import json
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import BACK, OK, PEEKS, develop, open_conversion, pick, pixels, shooting, words  # noqa: E402

FX, RAW = 'PEEK:0x5f0000:0x200', 'PEEK:0x5f17a0:0x60'
STATS = [FX, RAW] + PEEKS
PREFIX = 'm66-e'
GRAIN_ROUGHNESS, GRAIN_SIZE, MONO_WC, MONO_MG, STAMP = 0, 1, 18, 19, 13
EFFECTS = {'grain': {GRAIN_ROUGHNESS: 2, GRAIN_SIZE: 1}, 'mono': {MONO_WC: 5, MONO_MG: 12}, 'stamp': {STAMP: 1}, 'off': {}}


def fxsets(values):
    """A format 3 record (mod/x100t_fx_settings.h struct fx_settings_file): the current set (7) present with values."""
    b = bytearray(512)
    struct.pack_into('<8I', b, 0, 0x54535846, 3, 1, 512, 8, 52, 20, 0)
    struct.pack_into('<I', b, 32 + 52 * 7, 1)
    for index, value in values.items():
        b[36 + 52 * 7 + index] = value
    struct.pack_into('<I', b, 508, zlib.crc32(bytes(b[:508])))
    return bytes(b)


def convert(film):
    """From playback on the RAF: RAW CONVERSION, the film, MENU/OK, Q; the counters after."""
    return pick(film) + [OK] + develop() + STATS


def again():
    """RAW CONVERSION of the same RAF once more: after a conversion playback stays on the source frame. (A first pass,
    m66-e-grain-pass1 and m66-e-mono-pass1, pressed left first: that moved to the converted JPEG, which has no RAW
    CONVERSION, and OK opened ERASE.)"""
    return [OK, 'R:20', OK, 'R:200']     # a key first: pass2 ran 100 ticks idle first and the supply went off


def runs():
    base = shooting(0) + open_conversion() + STATS
    # One SAVE, at the end: a second pass (m66-e-grain-pass2, m66-e-mono-pass2) saved between the conversions and the
    # emulated supply turned off on the next step (NativeError: power hold released), as a card read mid-run did in M50.
    return {f'{PREFIX}-grain': base + convert(14) + again() + convert(14) + ['SAVE'],
            # The toned ACROS conversion is still processing when develop()'s OK arrives, so its STORE screen needs one
            # more OK (m66-e-mono-pass3 lost that OK and every later key landed one screen early, ending in CROP).
            f'{PREFIX}-mono': base + convert(20) + [OK, 'R:50'] + again() + convert(14) + ['SAVE'],
            f'{PREFIX}-stamp': base + convert(14) + ['SAVE'],
            f'{PREFIX}-off': base + convert(14) + ['SAVE']}


def raw_report(hexbytes):
    w = words(hexbytes)
    return dict(marked=w[22], passes=w[23] & 0xffff, skipped=w[23] >> 16)


def fx_report(hexbytes):
    w = words(hexbytes)
    return dict(runs=w[1], entered=w[8], starts=w[16], begins=w[17])


def check(qual, out):
    plain = pixels(qual / 'm66-a-conv-14' / 'save0' / 'DSCF0002.JPG')
    acros = pixels(qual.parent / 'qual65' / 'm65-b-conv-20' / 'save0' / 'DSCF0002.JPG')
    results = {}
    for name in runs():
        r = json.loads((qual / name / 'report.json').read_text())
        # One stage per FX peek (before any conversion, after each): STATS is [FX, RAW] + PEEKS, so the stage's RAW counters
        # are the RAW peek right after its FX peek (PEEKS repeats RAW elsewhere; those repeats are not stages).
        peeks = r['peeks']
        stages = [(peeks[i]['bytes'], peeks[i + 1]['bytes']) for i in range(len(peeks) - 1)
                  if peeks[i]['address'] == '0x5f0000' and peeks[i + 1]['address'] == '0x5f17a0']
        fxs, raws = [fx_report(f) for f, _ in stages], [raw_report(w) for _, w in stages]
        saves = r.get('saves', [])
        files = {f['path'].rsplit('/', 1)[1]: f for f in saves[-1]['files']} if saves else {}
        save = qual / name / f'save{len(saves) - 1}'
        res = dict(error=r.get('error'), raw=raws, fx=fxs, files=sorted(files), raf=files.get('DSCF0001.RAF', {}).get('sha256'))
        shot = pixels(save / 'DSCF0001.JPG')
        first = pixels(save / 'DSCF0002.JPG')
        effect = name.rsplit('-', 1)[1]
        # counters: before any conversion, after the first, after the second (when there is one)
        res['passes'] = [x['passes'] for x in raws]
        res['marked'] = [x['marked'] for x in raws]
        res['runs'] = [x['runs'] for x in fxs]
        single = res['passes'] == list(range(len(raws))) and res['marked'] == list(range(len(raws))) and \
            res['runs'] == [1 + k for k in range(len(raws))] and not any(x['skipped'] for x in raws)
        res['single_execution'] = single
        if effect == 'grain':
            second = pixels(save / 'DSCF0003.JPG')
            res['differs_from_plain'] = bool((first != plain).any())
            res['grain_energy'] = [round(float(abs(img[:, 1:].astype(int) - img[:, :-1].astype(int)).mean()), 3) for img in (plain, first, second)]
            res['second_differs_from_first'] = bool((second != first).any())      # a new seed per run
            res['pass'] = (res['error'] is None and single and res['differs_from_plain'] and
                           res['grain_energy'][1] > res['grain_energy'][0] and res['grain_energy'][2] > res['grain_energy'][0])
        elif effect == 'mono':
            second = pixels(save / 'DSCF0003.JPG')
            chroma = lambda img: float(abs(img[..., 0].astype(int) - img[..., 2].astype(int)).mean())
            res['acros_toned'] = bool((first != acros).any())
            res['chroma'] = dict(plain_acros=round(chroma(acros), 3), toned=round(chroma(first), 3))
            res['eterna_equal_plain'] = bool((second == plain).all())
            res['pass'] = (res['error'] is None and single and res['acros_toned'] and res['chroma']['toned'] > res['chroma']['plain_acros']
                           and res['eterna_equal_plain'])
        else:
            res['conversion_equal_plain'] = bool((first == plain).all())
            res['shot_differs_from_plain_shot'] = bool((shot != pixels(qual / 'm66-a-conv-14' / 'save0' / 'DSCF0001.JPG')).any())
            res['pass'] = (res['error'] is None and single and res['conversion_equal_plain'] and
                           (res['shot_differs_from_plain_shot'] if effect == 'stamp' else not res['shot_differs_from_plain_shot']))
        results[name] = res
    summary = dict(passed=sum(1 for v in results.values() if v['pass']), total=len(results))
    out.write_text(json.dumps(dict(summary=summary, results=results), indent=1, default=str) + '\n')
    print(json.dumps(summary))


def main():
    mode, qual = sys.argv[1], Path(sys.argv[2])
    if mode == 'steps':
        names = []
        for name, steps in runs().items():
            effect = name.rsplit('-', 1)[1]
            card = qual / f'{name}-FXSETS.BIN'
            card.write_bytes(fxsets(EFFECTS[effect]))
            (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
            (qual / f'{name}-args.txt').write_text(f'--card-file FUJIMOD/FXSETS.BIN={card.as_posix()}\n')
            names.append(name)
        (qual / 'conv-effects-runs.txt').write_text('\n'.join(names) + '\n')
        print(len(names), 'runs')
    else:
        check(qual, Path(sys.argv[3]))


if __name__ == '__main__':
    main()
