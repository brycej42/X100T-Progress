# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 WB SHIFT in RAW CONVERSION (X100T_M66_CARD_FILM_RAW_CONVERSION.md section WB SHIFT), experimental emulator
(build 4) with the mod replayed by experimental/m63_loader/run.py. Emulator only; no camera.

    python reports/m66_tools/wb_shift.py steps QUAL_DIR
    python reports/m66_tools/wb_shift.py check QUAL_DIR OUT.json

Every run: a FINE+RAW PROVIA shot of the reference film scene, then RAW CONVERSION with a film (PROVIA as shot, the
stock picker's second film, ETERNA, ACROS) and a WB SHIFT set on stock's grid (run m66-w-probe: right is R+, up is B+;
the grid shows R and B), then Q. Shifts: neutral, R+3, R-3, B+3, B-3, R+3 B-3.
Checks per film: every shifted conversion differs from the neutral one and moves the channel means the way the shift
names (R+ raises R/G, R- lowers it, B+ raises B/G, B- lowers it; the combined shift both); the MakerNote's WB fine tune
(0x100a) records exactly the shift set (20 per step); ACROS stays monochrome under every shift; the committed film code is the film's; the RAF
is unchanged."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import D, OK, PEEKS, RAW_ORDER, STOCK_KEYS, develop, open_conversion, pixels, shooting, words  # noqa: E402

R, L, U, DOWN = 'P:selector.right::4', 'P:selector.left::4', 'P:selector.up::4', D
SHIFTS = {'n': (0, 0), 'r3': (3, 0), 'rm3': (-3, 0), 'b3': (0, 3), 'bm3': (0, -3), 'r3bm3': (3, -3)}
FILMS = {'provia': None, 'stock2': ('stock', 1), 'eterna': ('added', 14), 'acros': ('added', 20)}
PREFIX = 'm66-w'


def shift_keys(r, b):
    """One grid step per press, with a short wait after each: back-to-back held presses repeated once on the grid (runs
    m66-w-provia-r3bm3 on plan-a3 and plan-final in qual66/qual66f set B-4 for B-3, the MakerNote recording -80)."""
    out = []
    for key in [R if r > 0 else L] * abs(r) + [U if b > 0 else DOWN] * abs(b):
        out += [key, 'R:10']
    return out


def steps(film, shift):
    out = shooting(0) + open_conversion()
    spec = FILMS[film]
    if spec is None:
        out += [D] * 4                                   # rows 0 -> 1 -> 3 (DYNAMIC RANGE dimmed) -> 4 -> 5 WB SHIFT
    else:
        position = spec[1] if spec[0] == 'stock' else STOCK_KEYS + RAW_ORDER.index(spec[1])
        out += [D, D, OK] + [D] * position + [OK] + [D, D]  # FILM SIMULATION (row 3), then WB SHIFT (row 5)
    out += [OK, 'R:50'] + shift_keys(*SHIFTS[shift]) + ['R:50', OK, 'R:50'] + PEEKS + develop() + ['SAVE']
    return out


def runs():
    return {f'{PREFIX}-{film}-{shift}': steps(film, shift) for film in FILMS for shift in SHIFTS}


def fine_tune(path):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
    from x100t_dev.metadata_audit import maker_note
    entry = maker_note(Path(path).read_bytes()).get('0x100a')
    if not entry:
        return None
    raw = bytes.fromhex(entry[2])
    return [int.from_bytes(raw[i:i + 4], 'little', signed=True) for i in range(0, len(raw), 4)]


def means(img):
    m = img.reshape(-1, 3).astype(float).mean(0)
    return dict(r_g=round(m[0] / m[1], 5), b_g=round(m[2] / m[1], 5), chroma=round(float(abs(img[..., 0].astype(int) - img[..., 2].astype(int)).mean()), 3))


def check(qual, out):
    results, raf = {}, None
    for film in FILMS:
        rows = {}
        for shift in SHIFTS:
            name = f'{PREFIX}-{film}-{shift}'
            r = json.loads((qual / name / 'report.json').read_text())
            files = {f['path'].rsplit('/', 1)[1]: f for f in r['saves'][-1]['files']} if r.get('saves') else {}
            save = qual / name / 'save0'
            img = pixels(save / 'DSCF0002.JPG')
            block = [words(p['bytes']) for p in r['peeks'] if p['address'] == '0xcbf34c']
            rows[shift] = dict(error=r.get('error'), m=means(img), fine_tune=fine_tune(save / 'DSCF0002.JPG'),
                               committed=hex(block[-1][2]) if block else None, raf=files.get('DSCF0001.RAF', {}).get('sha256'), img=img)
            raf = raf or rows[shift]['raf']
        neutral = rows['n']
        res = {}
        for shift, row in rows.items():
            r_, b_ = SHIFTS[shift]
            m, n = row['m'], neutral['m']
            ok = row['error'] is None and row['raf'] == raf
            if shift != 'n':
                ok &= bool((row['img'] != neutral['img']).any()) or film == 'acros'
            if film == 'acros':
                ok &= m['chroma'] < 1.5
            else:
                if r_:
                    ok &= (m['r_g'] > n['r_g']) == (r_ > 0)
                if b_:
                    ok &= (m['b_g'] > n['b_g']) == (b_ > 0)
            ok &= row['fine_tune'] == [20 * r_, 20 * b_]   # the MakerNote's fine tune is the shift x 20 (run m66-w-probe)
            res[shift] = dict(pass_=bool(ok), **{k: v for k, v in row.items() if k != 'img'})
        if FILMS[film] and FILMS[film][0] == 'added':
            for shift in res:
                res[shift]['pass_'] &= res[shift]['committed'] == hex(0x100 | FILMS[film][1])
        results[film] = res
    flat = [v['pass_'] for f in results.values() for v in f.values()]
    summary = dict(passed=sum(flat), total=len(flat), raf=raf)
    out.write_text(json.dumps(dict(summary=summary, results=results), indent=1, default=str) + '\n')
    print(json.dumps(summary))


def main():
    mode, qual = sys.argv[1], Path(sys.argv[2])
    if mode == 'steps':
        for name, s in runs().items():
            (qual / f'{name}-steps.txt').write_bytes((' '.join(s) + '\n').encode())
        (qual / 'wb-shift-runs.txt').write_bytes(('\n'.join(runs()) + '\n').encode())
        print(len(runs()), 'runs')
    else:
        check(qual, Path(sys.argv[3]))


if __name__ == '__main__':
    main()
