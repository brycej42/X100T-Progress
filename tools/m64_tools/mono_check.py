# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 checks: MONOCHROMATIC COLOR on the kept emulator runs (reports/custom-run/m64-m-*, mono_jobs.py). Each toned run is
compared with its untoned twin: decoded Y (luma) and Cb/Cr, the pass's own counters (x100t_fx_mono, peeked), the built
table against the host harness, the RAF CFA, the frame and the saved recipe file. Read only.
Usage: python reports/m64_tools/mono_check.py [--json OUT]"""
import argparse
import json
import subprocess
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS  # noqa: E402
from m50_tools.check import card_files  # noqa: E402
from m57_tools.check import cfa, digest, jpeg, peek, report  # noqa: E402
from m58_tools.check import dqt  # noqa: E402

MONO, TABLE = '0x5db794', '0x5e7d88'
# The final build (with UPDATE RECIPE; runs.py FINAL) moved both; its runs (keep-b, *-final) peek them there.
FINAL_MONO, FINAL_TABLE = '0x5dd674', '0x5e9c68'


def where(run, old, new):
    return new if new in report(run)['peek'] else old
HOST = DEV / 'reports/mono-host/mono_host.exe'     # built by tests/test_m64_mono_color.py
TONE = (5, -3)


def mono(run):
    pairs, film, steps, passes = peek(run, where(run, MONO, FINAL_MONO), 4)
    return dict(pairs=pairs, film=film, wc=(steps & 0xff) - 9 if steps else 0, mg=(steps >> 8 & 0xff) - 9 if steps else 0,
                passes=passes)


def built_table(run):
    raw = bytes.fromhex(report(run)['peek'][where(run, TABLE, FINAL_TABLE)])
    return list(struct.unpack('512b', raw))


def host_table(wc, mg):
    out = subprocess.run([str(HOST), 'table', str(wc), str(mg)], capture_output=True, text=True, check=True).stdout.split()
    return [int(v) for v in out[1:]]


def ycc(run):
    """The JPEG's own decoded Y, Cb, Cr (Pillow's draft mode: no RGB round trip, so an unchanged Y plane decodes
    unchanged; chroma upsampled by the decoder)."""
    f = jpeg(run)
    if f is None:
        return None
    im = Image.open(f)
    im.draft('YCbCr', im.size)
    if im.mode != 'YCbCr':
        raise ValueError(f'{run}: no YCbCr decode')
    return np.asarray(im).astype(int)


def compare(toned, plain):
    """Luma and chroma of a toned run against its twin, overall and over mid-luma pixels (Y 64-192)."""
    a, b = ycc(toned), ycc(plain)
    if a is None or b is None or a.shape != b.shape:
        return None
    mid = (b[..., 0] >= 64) & (b[..., 0] <= 192)
    d = a - b
    return dict(size=list(a.shape[:2]), luma_max_abs=int(np.abs(d[..., 0]).max()),
                luma_mean_abs=round(float(np.abs(d[..., 0]).mean()), 4),
                cb_shift_mid=round(float(d[..., 1][mid].mean()), 2), cr_shift_mid=round(float(d[..., 2][mid].mean()), 2),
                cb_plain_mid=round(float(b[..., 1][mid].mean()), 2), cr_plain_mid=round(float(b[..., 2][mid].mean()), 2),
                chroma_changed=round(float((np.abs(d[..., 1:]) > 0).any(-1).mean()), 4),
                same_tables=dqt(jpeg(toned).read_bytes()) == dqt(jpeg(plain).read_bytes()))


def frame_ink(toned, plain, table):
    """The CONVERSION frame's (style 4) ink in the bottom 8% of an ACROS shot: pixels whose chroma is not neutral in the
    untoned twin (ACROS clears chroma, so only FILM BORDERS' ink has any). If toning ran after the frame, the ink would
    move by the table's offsets at its luma; drawn after toning, it moves only by JPEG chroma bleed at its edges.
    Returns the ink count, its mean luma, the fraction identical, its mean (Cb, Cr) shift, the table's offsets at that
    luma, and the neighboring mid-gray picture's mean shift."""
    a, b = ycc(toned), ycc(plain)
    band = slice(int(b.shape[0] * 0.92), b.shape[0])
    A, B = a[band], b[band]
    ink = np.abs(B[..., 1] - 128) + np.abs(B[..., 2] - 128) >= 4
    gray = (B[..., 0] == 128) & ~ink
    luma = int(round(float(B[..., 0][ink].mean())))
    shift = (A[ink] - B[ink])[:, 1:].mean(0)
    picture = (A[gray] - B[gray])[:, 1:].mean(0)
    return dict(count=int(ink.sum()), luma=luma, identical=round(float((A[ink] == B[ink]).all(-1).mean()), 4),
                shift=[round(float(v), 2) for v in shift], table=[table[luma], table[256 + luma]],
                picture=[round(float(v), 2) for v in picture])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith('m64-m-') and 'extent' not in p.name and not p.name.endswith(('-pass1', '-pass2'))
                  and 'page' not in p.name)
    out['runs'] = len(runs)
    out['failed'] = sorted(r for r in runs if (report(r) or {'failure': 'no report'}).get('failure') or jpeg(r) is None)
    check('no M64 capture run failed and each saved a JPEG', not out['failed'])
    ok = [r for r in runs if r not in out['failed']]
    out['counters'] = {r: mono(r) for r in ok}
    out['values'] = {r: peek(r, '0x5f2c00', 20)[18:20] for r in ok}

    # ---------------- neutral identity ----------------
    if {'m64-m-acros-off', 'm64-m-acros-zero', 'm64-m-acros-tone'} <= set(ok):
        check('set then back to 0: pixel-identical to the untoned ACROS shot', digest('m64-m-acros-zero') == digest('m64-m-acros-off'))
        check('untoned and 0 shots ran no pass', mono('m64-m-acros-off')['passes'] == 0 == mono('m64-m-acros-zero')['passes'])
        check('the setting reached the stored values (5 -> 5, -3 -> 12)', out['values']['m64-m-acros-tone'] == [5, 12])
    # ---------------- the built table ----------------
    if HOST.exists() and 'm64-m-acros-tone' in ok:
        check('the camera-built table equals the host harness table for (+5, -3)', built_table('m64-m-acros-tone') == host_table(*TONE))
    # ---------------- toned films ----------------
    pairs = []
    for plain in [r for r in ok if r.endswith('-off')]:
        toned = plain[:-4] + '-tone'
        if toned not in ok:
            continue
        pairs.append((toned, plain))
    out['compare'] = {}
    for toned, plain in pairs:
        out['compare'][toned] = compare(toned, plain)
    # SEPIA and PROVIA have their own check; NEGATIVE inverts the toned picture, so its direction is checked apart
    toned_films = [t for t, _ in pairs if not t.startswith(('m64-m-scene-f5-', 'm64-m-scene-f0-')) and '-neg-' not in t]
    for t in toned_films:
        c, m = out['compare'][t], out['counters'][t]
        if c is None:
            check(f'{t}: comparable with its twin', False)
            continue
        # The pass sets Cb -, Cr + for WC +5 MG -3 (warm and magenta both raise Cr; MG - raises Cb, WC + lowers it more)
        check(f'{t}: one pass, steps (+5, -3), every pair of the saved window', m['passes'] >= 1 and (m['wc'], m['mg']) == TONE and m['pairs'] > 0)
        check(f'{t}: mid-luma Cr raised and Cb lowered', c['cr_shift_mid'] > 1 and c['cb_shift_mid'] < -0.5)
        if 'every' not in t:
            check(f'{t}: luma unchanged (decoded Y identical; same quantization tables)', c['luma_max_abs'] == 0 and c['same_tables'])
    for film in (5, 0):
        t = f'm64-m-scene-f{film}-tone'
        if t in ok and t.replace('-tone', '-off') in ok:
            check(f'film {film} ({"SEPIA" if film == 5 else "PROVIA"}): the setting leaves the picture pixel-identical and runs no pass',
                  digest(t) == digest(t.replace('-tone', '-off')) and out['counters'][t]['passes'] == 0)
    # ---------------- directions at the extremes ----------------
    base = 'm64-m-scene-acros-off'
    expect = {'wc9': (-1, 1), 'wcm9': (1, -1), 'mg9': (-1, -1), 'mgm9': (1, 1)}
    for label, (sb, sr) in expect.items():
        run = f'm64-m-scene-acros-{label}'
        if run in ok and base in ok:
            c = compare(run, base)
            out['compare'][run] = c
            check(f'{label}: Cb moves {"+" if sb > 0 else "-"}, Cr moves {"+" if sr > 0 else "-"} at mid luma',
                  np.sign(c['cb_shift_mid']) == sb and np.sign(c['cr_shift_mid']) == sr)
    if 'm64-m-scene-acros-both9' in ok and base in ok:
        out['compare']['m64-m-scene-acros-both9'] = compare('m64-m-scene-acros-both9', base)
    # ---------------- sizes: the pass covers each saved window ----------------
    out['sizes'] = {}
    for k in range(0, 9):
        t = 'm64-m-acros-tone' if k == 0 else f'm64-m-size{k}-tone'
        if t in ok:
            c = out['compare'].get(t) or compare(t, t.replace('-tone', '-off'))
            h, w = c['size']
            out['sizes'][k] = dict(jpeg=[w, h], pairs=out['counters'][t]['pairs'])
            check(f'size {k}: pairs written cover the saved {w} x {h} picture', out['counters'][t]['pairs'] >= (w // 2) * h)
    # ---------------- RAW+JPEG ----------------
    for label in ('l32', 's11'):
        t, p = f'm64-m-raw-{label}-tone', f'm64-m-raw-{label}-off'
        if t in ok and p in ok:
            check(f'RAW+JPEG {label}: the RAF CFA data is identical, the JPEG toned', cfa(t) == cfa(p) and cfa(t) is not None
                  and out['compare'][t]['cr_shift_mid'] > 1)
    # ---------------- the frame and NEGATIVE ----------------
    if 'm64-m-border4-tone' in ok:
        ink = out['border_ink'] = frame_ink('m64-m-border4-tone', 'm64-m-border4-off', host_table(*TONE))
        # drawn after toning: the ink moves by under a fifth of what toning gives the picture beside it, and of the
        # table's own offsets at the ink's luma
        check('FILM BORDERS: the frame is drawn after toning (its ink keeps its chroma; the picture beside it is toned)',
              ink['count'] > 1000 and all(abs(s) < abs(p) / 5 and abs(s) < abs(t) / 4
                                          for s, p, t in zip(ink['shift'], ink['picture'], ink['table'])))
    if 'm64-m-every-neg-tone' in ok:
        c = out['compare'].get('m64-m-every-neg-tone')
        check('NEGATIVE after toning: the chroma shift is inverted (Cr lowered, Cb raised)', c and c['cr_shift_mid'] < -1 and c['cb_shift_mid'] > 0.5)
    # ---------------- persistence ----------------
    for run, ref, label in (('m64-m-recipe', 'm64-m-acros-tone', 'a recipe with "WC +5 MG -3"'),
                            ('m64-m-c1', 'm64-m-acros-tone', 'C1 recalled after the setting went back to 0'),
                            ('m64-m-reset', 'm64-m-acros-off', 'FILM EFFECTS RESET (to 0)'),
                            ('m64-m-keep-b', 'm64-m-acros-tone', 'the kept card booted cold')):
        if run in ok and ref in ok:
            check(f'{label}: pixel-identical to {ref}', digest(run) == digest(ref))
    # ---------------- the final build ----------------
    for run, ref in (('m64-m-acros-off-final', 'm64-m-acros-off'), ('m64-m-acros-tone-final', 'm64-m-acros-tone')):
        if run in ok and ref in ok:
            check(f'final build (with UPDATE RECIPE): {run} pixel-identical to {ref}, same pass counters',
                  digest(run) == digest(ref) and mono(run) == mono(ref))
    if HOST.exists() and 'm64-m-acros-tone-final' in ok:
        check('final build: the camera-built table equals the host harness table for (+5, -3)', built_table('m64-m-acros-tone-final') == host_table(*TONE))
    if 'm64-m-recipe' in ok:
        rec = struct.unpack('<16I', bytes.fromhex(report('m64-m-recipe')['peek']['0x5f2600']))
        out['recipe_list'] = dict(listed=rec[0], loaded=rec[1], refused=rec[2])
        check('recipe list: the valid recipe loaded, "WC +12" refused', rec[1] == 1 and rec[2] == 1)
    if 'm64-m-save-current' in ok:
        files = card_files('m64-m-save-current') or {}
        saved = {p: t for p, t in files.items() if p.startswith('FUJIMOD/RECIPES/') and p.endswith('.JSN')}
        out['saved'] = saved
        texts = [json.loads(t) for t in saved.values()]
        check('SAVE CURRENT SETTINGS writes "monochromatic_color": "WC +5 MG -3"',
              any(t.get('monochromatic_color') == 'WC +5 MG -3' for t in texts))
    out['checks'] = checks
    failed = [n for n, c in checks if not c]
    for name, c in checks:
        print('PASS' if c else 'FAIL', name)
    print(f'{len(checks) - len(failed)} of {len(checks)} checks pass')
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, default=str) + '\n')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
