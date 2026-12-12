# SPDX-License-Identifier: GPL-2.0-or-later
"""M67 Track A: every mod effect in RAW CONVERSION, one at a time, then combined (X100T_M67_RAW_CONVERSION_EFFECTS.md).
Experimental emulator (build 4), mod replayed from the final install plan by experimental/m63_loader/run.py. The card
holds the films fixture and a format 3 FUJIMOD/FXSETS.BIN whose current set carries the effect under test, live from
boot (reports/m66_tools/conv_effects.py fxsets). Emulator only; no camera.

    python reports/m67_tools/conv_matrix.py steps QUAL_DIR
    python reports/m67_tools/conv_matrix.py check QUAL_DIR OUT.json

Runs, for each effect E:
  m67-c-E   FINE+RAW PROVIA shot of the reference scene, then RAW CONVERSION to ETERNA (MONOCHROMATIC COLOR: ACROS)
  m67-s-E   for deterministic effects: an ETERNA (ACROS) shot with the same settings, no conversion. A conversion's
            pass must give the pixels a shot of the developed film gets (M66 established that a plain conversion
            equals the shot of its film)
Checks per conversion run: no error; the RAF equals the reference PROVIA RAF (M66 m66-a-conv-14) byte for byte;
one conversion marked and one pass, RUNS 1 -> 2, none skipped (single execution); 4896 x 3264 JPEG; the conversion
differs from the plain ETERNA conversion (DATE STAMP: equal, it is not applied in a conversion; OFF: equal); and, where
a shot run exists, the conversion is pixel-identical to it."""
import json
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import BACK, OK, PEEKS, develop, open_conversion, pick, pixels, shooting, words  # noqa: E402
from m66_tools.conv_effects import fxsets  # noqa: E402

FX, RAW = 'PEEK:0x5f0000:0x200', 'PEEK:0x5f17a0:0x60'
STATS = [FX, RAW] + PEEKS
ETERNA, ACROS = 14, 20
# fx_setting value indices (mod/x100t_fx_settings.h) and the value set for each effect
GRAIN = {0: 2, 1: 1}                 # ROUGHNESS STRONG, SIZE LARGE
EFFECTS = {
    'grain': (GRAIN, ETERNA, False),
    'halation': ({2: 2}, ETERNA, True),          # HALATION STRENGTH index 2
    'chrome': ({4: 2}, ETERNA, True),            # COLOR CHROME EFFECT STRONG
    'blue': ({5: 2}, ETERNA, True),              # COLOR CHROME FX BLUE STRONG
    'clarity': ({7: 3}, ETERNA, True),           # CLARITY +3
    'leaks': ({8: 2}, ETERNA, False),            # LIGHT LEAKS index 2 (seeded)
    'expired': ({10: 1}, ETERNA, False),         # LIGHT LEAKS EXPIRED ON (seeded)
    'borders': ({11: 1}, ETERNA, True),          # FILM BORDERS ON
    'negative': ({17: 1}, ETERNA, True),         # NEGATIVE ON
    'stamp': ({13: 1}, ETERNA, False),           # DATE STAMP ON: not applied in a conversion
    'mono': ({18: 5, 19: 12}, ACROS, True),      # MONOCHROMATIC COLOR WC +5 MG -3, on ACROS
    'combined': ({0: 2, 1: 1, 2: 2, 4: 2, 5: 2, 7: 3, 8: 2, 10: 1, 11: 1, 13: 1, 17: 1, 18: 5, 19: 12}, ETERNA, False),
    'off': ({}, ETERNA, True),
}
REFERENCE = 'm66-a-conv-14'          # qual66f: plan-final, plain PROVIA shot, plain ETERNA conversion
# Extra million-instruction waits (after the shot, after development) for the heavy passes. The first pass of these runs
# (kept as NAME-pass1) used none: NEGATIVE's and the combined shot pass was still running when playback's keys came
# (RUNS 0 at the first peek), CLARITY's run lost a key and ended on CROP, and EXPIRED's and MONOCHROMATIC COLOR's
# conversions passed (RUNS 2) but were not yet written when SAVE came. With these waits (NAME-pass2) the emulated camera
# powered itself off during the wait after development (NativeError: supply off), as M66's pass2 did after a
# conversion, so these runs read the card as the camera left it (run.py --save-on-supply-off; the save is flagged).
WAITS = {'clarity': (600, 900), 'expired': (300, 900), 'negative': (1500, 1500), 'mono': (300, 900), 'combined': (2400, 2400)}


def runs():
    out = {}
    for name, (values, film, deterministic) in EFFECTS.items():
        shot, dev = WAITS.get(name, (0, 0))
        opened = open_conversion()
        if shot:
            opened = opened[:1] + [f'R:{shot}'] + opened[1:]
        out[f'm67-c-{name}'] = (shooting(0) + opened + STATS + pick(film) + [OK] + develop() + ([f'R:{dev}'] if dev else []) +
                                STATS + ['SAVE'])
        if deterministic:
            out[f'm67-s-{name}'] = shooting(film) + ['SHOT', 'P:playback_button', 'R:100'] + STATS + ['SAVE']
    return out


def stage_counters(report):
    peeks = report['peeks']
    out = []
    for i in range(len(peeks) - 1):
        if peeks[i]['address'] == '0x5f0000' and peeks[i + 1]['address'] == '0x5f17a0':
            fx, raw = words(peeks[i]['bytes']), words(peeks[i + 1]['bytes'])
            out.append(dict(runs=fx[1], marked=raw[22], passes=raw[23] & 0xffff, skipped=raw[23] >> 16))
    return out


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def last_save(qual, name):
    r = json.loads((qual / name / 'report.json').read_text())
    return r, qual / name / f"save{len(r.get('saves', [])) - 1}"


def raw_data(path):
    """The RAF's CFA data (header words at 100 and 104, big endian: offset, length). The RAF's embedded preview JPEG
    carries the live effects of the shot, so whole-file equality with the plain reference is not expected."""
    b = path.read_bytes()
    offset, length = int.from_bytes(b[100:104], 'big'), int.from_bytes(b[104:108], 'big')
    return hashlib.sha256(b[offset:offset + length]).hexdigest()


def fx_words(report):
    return [words(p['bytes']) for p in report['peeks'] if p['address'] == '0x5f0000']


def raf_sizes(report):
    """DSCF0001.RAF's size on the card at every step after the shot: one value means no step rewrote it."""
    sizes = set()

    def walk(entries):
        for e in entries:
            if e.get('path') == '/DCIM/100_FUJI/DSCF0001.RAF':
                sizes.add(e['bytes'])
            walk(e.get('children', []))
    for step in report['steps']:
        walk((step.get('card') or {}).get('entries', []))
    return sorted(sizes)


# x100t_fx words (mod/x100t_still_effects.c): 10 chrome pairs changed, 29 halation pixels lit, 35 lease acquires,
# 37 lease skips (halation and clarity need the lease; without it their pass returns untouched)
CHROME_PAIRS, HALO_LIT, LEASE_ACQUIRES, LEASE_SKIPS = 10, 29, 35, 37


def check(qual, out):
    ref_dir = qual.parent / 'qual66f' / REFERENCE / 'save0'
    plain, ref_raw = pixels(ref_dir / 'DSCF0002.JPG'), raw_data(ref_dir / 'DSCF0001.RAF')
    acros_plain = pixels(qual.parent / 'qual65' / 'm65-b-conv-20' / 'save0' / 'DSCF0002.JPG')
    results = {}
    for name, (values, film, deterministic) in EFFECTS.items():
        run = f'm67-c-{name}'
        r, save = last_save(qual, run)
        res = dict(error=r.get('error'), values=values, film=film)
        res['saves'] = [{k: s.get(k) for k in ('step', 'after_supply_off')} for s in r.get('saves', [])]
        late = bool(r.get('saves')) and r['saves'][-1].get('after_supply_off')
        # A flagged save (run.py --save-on-supply-off) carries the emulated stock auto power-off as its error
        res['error_accepted'] = res['error'] is None or bool(late and str(res['error']).startswith('NativeError: supply off'))
        counters = stage_counters(r)
        res['counters'] = counters
        fx = fx_words(r)
        res['fx_after'] = {k: fx[-1][i] for k, i in (('chrome_pairs', CHROME_PAIRS), ('halo_lit', HALO_LIT),
                                                      ('lease_acquires', LEASE_ACQUIRES), ('lease_skips', LEASE_SKIPS))}
        res['fx_after_shot'] = {k: fx[0][i] for k, i in (('chrome_pairs', CHROME_PAIRS), ('halo_lit', HALO_LIT),
                                                          ('lease_acquires', LEASE_ACQUIRES), ('lease_skips', LEASE_SKIPS))}
        res['single_execution'] = (len(counters) == 2 and [c['marked'] for c in counters] == [0, 1] and
                                   [c['passes'] for c in counters] == [0, 1] and [c['runs'] for c in counters] == [1, 2] and
                                   not any(c['skipped'] for c in counters))
        res['raf_sizes'] = raf_sizes(r)
        res['raf_raw_equal_reference'] = (save / 'DSCF0001.RAF').exists() and raw_data(save / 'DSCF0001.RAF') == ref_raw
        res['raf_unchanged'] = len(res['raf_sizes']) == 1 and res['raf_raw_equal_reference']
        if not (save / 'DSCF0002.JPG').exists():
            res['missing'] = ['DSCF0002.JPG']
            res['outcome'] = 'not written before the emulated stock auto power-off'
            res['pass'] = False
            results[name] = res
            continue
        conv = pixels(save / 'DSCF0002.JPG')
        res['size'] = [int(conv.shape[1]), int(conv.shape[0])]
        base = acros_plain if film == ACROS else plain
        diff = abs(conv.astype(int) - base.astype(int))
        res['mean_abs_diff_vs_plain'] = round(float(diff.mean()), 4)
        res['changed_fraction'] = round(float((diff.max(axis=2) > 0).mean()), 4)
        res['equal_plain'] = bool((diff == 0).all())
        if deterministic:
            _, shot_save = last_save(qual, f'm67-s-{name}')
            shot = pixels(shot_save / 'DSCF0001.JPG')
            res['equal_shot_of_film'] = bool(shot.shape == conv.shape and (shot == conv).all())
            if name == 'borders' and shot.shape == conv.shape and not res['equal_shot_of_film']:
                # FILM BORDERS prints the frame number on the edge, and its sprocket and edge-code layout follows it:
                # the conversion is file 2, the shot file 1 (m67-borders-diff.png). Inside a 300-pixel band the two
                # must be equal; the band's differing fraction is recorded.
                band = 300
                inner = (shot[band:-band, band:-band] == conv[band:-band, band:-band]).all()
                res['edge_print_differs'] = round(float((abs(shot.astype(int) - conv.astype(int)).max(axis=2) > 8).mean()), 4)
                res['equal_shot_inside_edge'] = bool(inner)
                res['equal_shot_of_film'] = bool(inner)
        if name in ('stamp', 'off'):
            res['outcome'] = 'equal to the plain conversion, as expected'
            expect_plain = True
        elif res['equal_plain'] and res['fx_after']['lease_skips'] > res['fx_after_shot']['lease_skips']:
            res['outcome'] = 'not applied: the conversion pass found the lease unusable (lease skip counted)'
            expect_plain = False
        elif res['equal_plain'] and name in ('chrome', 'blue') and not res['fx_after']['chrome_pairs']:
            res['outcome'] = 'no pixel changed: the reference scene is near-neutral (0 chrome pairs, shot and conversion)'
            expect_plain = False
        elif res['equal_plain']:
            res['outcome'] = 'not applied in the conversion (cause not established by the counters)'
            expect_plain = False
        else:
            res['outcome'] = 'applied'
            expect_plain = False
        ok = (res['error_accepted'] and res['single_execution'] and res['raf_unchanged'] and res['size'] == [4896, 3264]
              and res['equal_plain'] == expect_plain and res.get('equal_shot_of_film', True))
        res['pass'] = ok
        results[name] = res
    summary = dict(passed=sum(1 for v in results.values() if v['pass']), total=len(results))
    out.write_text(json.dumps(dict(summary=summary, results=results), indent=1, default=str) + '\n')
    print(json.dumps(summary))
    for k, v in results.items():
        print(k, v['pass'], v.get('outcome'), {x: v.get(x) for x in ('error_accepted', 'single_execution', 'raf_unchanged',
                                                                    'raf_sizes', 'size', 'equal_plain', 'equal_shot_of_film',
                                                                    'mean_abs_diff_vs_plain', 'fx_after')})


def main():
    mode, qual = sys.argv[1], Path(sys.argv[2])
    if mode == 'steps':
        names = []
        for name, steps in runs().items():
            effect = name.split('-', 2)[2]
            card = qual / f'{name}-FXSETS.BIN'
            card.write_bytes(fxsets(EFFECTS[effect][0]))
            (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
            late = ' --save-on-supply-off' if name.startswith('m67-c-') and effect in WAITS else ''
            (qual / f'{name}-args.txt').write_text(f'--card-file FUJIMOD/FXSETS.BIN={card.as_posix()}{late}\n')
            names.append(name)
        (qual / 'conv-matrix-runs.txt').write_text('\n'.join(names) + '\n')
        print(len(names), 'runs')
    else:
        check(qual, Path(sys.argv[3]))


if __name__ == '__main__':
    main()
