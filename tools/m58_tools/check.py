# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 checks: NEGATIVE and the ULTRAFINE core on the kept emulator runs (reports/custom-run/m58-n-*, m58-u-*), against
M57's runs and M58's stock traces. Read only. Usage: python reports/m58_tools/check.py [--json OUT]"""
import argparse
import hashlib
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.raw import raf_parts  # noqa: E402
from m47_tools.runs import RUNS  # noqa: E402
from m57_tools.check import cfa, digest, exif_time, image, jpeg, peek, report, stamp_report  # noqa: E402
from x100t_dev import negative_model as nm  # noqa: E402

PREPARE, SCALE, SUBMIT, RETRY = 0x1cb54c0, 0x10c205c, 0x1cb553c, 0x1cb55e4


def values(run):
    return peek(run, '0x5f2c00', 18)


def manage(run, word):
    return peek(run, '0x5f2a00', 64)[word]


def quality_words(run):
    w = peek(run, '0x5f2ca0', 8)
    return dict(zip(('mode', 'armed', 'written', 'refused', 'prepares', 'channel', 'scale', 'kind'), w))


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path else None


def rgb(run):
    f = jpeg(run)
    return np.asarray(Image.open(f).convert('RGB')).astype(float) if f else None


def dqt(data):
    """The JPEG's quantization tables: {id: 64 values in file order}."""
    tables, i = {}, 2
    while i + 4 <= len(data) and data[i] == 0xff:
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker == 0xdb:
            j = i + 4
            while j < i + 2 + length:
                pq, tq = data[j] >> 4, data[j] & 15
                n = 128 if pq else 64
                fmt = '>64H' if pq else '64B'
                tables[tq] = list(struct.unpack(fmt, data[j + 1:j + 1 + n]))
                j += 1 + n
        if marker == 0xda:
            break
        i += 2 + length
    return tables


def sampling(data):
    i = 2
    while i + 4 <= len(data) and data[i] == 0xff:
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker == 0xc0:
            n = data[i + 9]
            return [(data[i + 10 + 3 * k] , data[i + 11 + 3 * k] >> 4, data[i + 11 + 3 * k] & 15) for k in range(n)]
        i += 2 + length
    return None


def inverted(run):
    """The negative JPEG inverted as standard inversion would, with the film's own levels (negative_model.invert),
    then the mean absolute difference from the positive of the same scene, per channel, in sRGB codes."""
    a = rgb(run)
    lut = [np.array([nm.invert(max(v, 1), ch) for v in range(256)]) for ch in range(3)]
    return np.stack([lut[ch][a[..., ch].astype(int)] for ch in range(3)], -1)


def calls(run, point):
    out = {}
    for log in (report(run) or {}).get('call_logs', []):
        for k, n in log['calls'].items():
            if k.startswith('%#x ' % point):
                out[k] = out.get(k, 0) + n
    return out


def retry_scales(run):
    """The scales stock's table preparation was given, in order of first appearance (the primary's retries)."""
    scales = []
    for k in calls(run, PREPARE):
        r1 = int(k.split('r1=')[1].split()[0], 16)
        scales.append(r1)
    return scales


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith(('m58-n-', 'm58-u-', 'm58-q-')) and 'trace' not in p.name)
    out['runs'] = len(runs)
    out['failed'] = sorted(r for r in runs if (report(r) or {'failure': 'no report'}).get('failure'))
    check('no M58 run failed', not out['failed'])

    # ---------------- NEGATIVE ----------------
    if 'm58-n-off' in runs:
        check('NEGATIVE OFF: the JPEG file is byte-identical to M57\'s m57-n-off', file_hash(jpeg('m58-n-off')) == file_hash(jpeg('m57-n-off')))
        check('NEGATIVE ON then OFF: pixel-identical to m57-n-off', digest('m58-n-on-off') == digest('m57-n-off'))
        check('DATE STAMP after the row move: pixel-identical to M57\'s m57-n-format0', digest('m58-n-off-stamp') == digest('m57-n-format0'))
        check('NEGATIVE OFF reports nothing (manage words 62, 63)', (manage('m58-n-off', 62), manage('m58-n-off', 63)) == (0, 0))
    pos = rgb('m57-n-off')
    neg_runs = {}
    for run in [r for r in runs if r.startswith('m58-n-') and r not in ('m58-n-off', 'm58-n-off-stamp', 'm58-n-on-off', 'm58-n-page',
                                                                         'm58-n-scene-every-positive', 'm58-n-keep-b')]:
        a = rgb(run)
        if a is None:
            continue
        neg_runs[run] = dict(values=values(run)[17], pairs=manage(run, 62), holes=manage(run, 63), size=list(a.shape[:2]),
                             mean_rgb=[round(float(a[..., c].mean()), 1) for c in range(3)])
    out['negative'] = neg_runs
    if 'm58-n-on' in neg_runs:
        a = rgb('m58-n-on')
        y_neg = a @ [0.299, 0.587, 0.114]
        y_pos = pos @ [0.299, 0.587, 0.114]
        corr = float(np.corrcoef(y_neg.ravel()[::97], y_pos.ravel()[::97])[0, 1])
        back = inverted('m58-n-on')
        err = [round(float(np.abs(back[..., c] - pos[..., c]).mean()), 2) for c in range(3)]
        out['negative_on'] = dict(luma_correlation_with_positive=round(corr, 4), inversion_mean_abs_error=err)
        check('NEGATIVE ON: value 17 reached the pass; every pair of the 4896 x 3264 window negated',
              neg_runs['m58-n-on']['values'] == 1 and neg_runs['m58-n-on']['pairs'] == 2448 * 3264)
        check('NEGATIVE ON is inverted (luma anti-correlated with the positive, r < -0.9)', corr < -0.9)
        m = neg_runs['m58-n-on']['mean_rgb']
        check('NEGATIVE ON sits on an orange base (mean R > G > B)', m[0] > m[1] > m[2])
        check('standard inversion with the film\'s levels returns the positive (mean error < 6 codes per channel)', max(err) < 6)
    for k in range(1, 9):
        r = f'm58-n-size{k}'
        if r in neg_runs:
            check(f'{r}: negated over its saved window', neg_runs[r]['values'] == 1 and neg_runs[r]['pairs'] > 0)
    for b in range(5):
        r = f'm58-n-border{b}'
        if r in neg_runs:
            holes = neg_runs[r]['holes']
            check(f'{r}: frame drawn on the negative; perforations as empty film: {holes}', (holes > 0) == (b in (0, 1, 4)))
    if 'm58-n-border0' in neg_runs:
        a = rgb('m58-n-border0')
        corner = [round(float(v), 1) for v in a[4:24, 40:200].reshape(-1, 3).mean(0)]
        out['border0_rebate_rgb'] = corner
        check('35MM NEGATIVE rebate is the clear base (orange, near (236, 170, 118), JPEG tolerance 14)',
              all(abs(c - b) < 14 for c, b in zip(corner, nm.BASE)))
    for r in ('m58-n-border0-stamp', 'm58-n-border4-s11-stamp', 'm58-n-scene-every'):
        if r in neg_runs:
            rep, when = stamp_report(r), exif_time(r)
            check(f'{r}: the stamp is drawn after NEGATIVE, date = EXIF ({when})',
                  rep['result'] and when is not None and rep['date'] == (when.year, when.month, when.day))
    for r, base in (('m58-n-raw-l32', 'm57-n-raw-l32-off'), ('m58-n-raw-s11', 'm57-n-raw-s11')):
        if r in neg_runs:
            check(f'{r}: RAF sensor data identical to {base}', cfa(r) is not None and cfa(r) == cfa(base))
            check(f'{r}: the JPEG is negated', neg_runs[r]['pairs'] > 0)
            passes = [p['end_instructions'] - p['start_instructions'] for p in report(r)['passes']]
            # A repeat skipped by the once-per-capture rule leaves no pass record (M57's RAW+JPEG runs record one);
            # the double negation recorded two (attempts/batch2-repeat).
            check(f'{r}: the plane is negated once (one recorded pass; the main encode is a skipped repeat: {passes})',
                  len(passes) == 1)
    if 'm58-n-raw-l32' in neg_runs:
        back, base = inverted('m58-n-raw-l32'), rgb('m57-n-raw-l32-off')
        err = [round(float(np.abs(back[..., c] - base[..., c]).mean()), 2) for c in range(3)]
        out['raw_l32_inversion_error'] = err
        check(f'RAW+JPEG L 3:2: standard inversion returns the M57 positive (mean error {err} < 6 codes)', max(err) < 6)
    if 'm58-n-scene-acros' in neg_runs:
        check('monochrome film (ACROS) is negated too, on the orange base (no special case)',
              neg_runs['m58-n-scene-acros']['pairs'] > 0 and neg_runs['m58-n-scene-acros']['mean_rgb'][0] > neg_runs['m58-n-scene-acros']['mean_rgb'][2])
    if 'm58-n-recipe' in runs:
        check('recipe key negative: on applies NEGATIVE', values('m58-n-recipe')[17] == 1)
        check('a recipe with an invalid negative value ("yes") is refused whole (one of two listed)', peek('m58-n-recipe', '0x5f2600', 16)[12] == 1)
    if 'm58-n-c1' in runs:
        check('C1 saves and recalls NEGATIVE', values('m58-n-c1')[17] == 1)
    if 'm58-n-reset' in runs:
        check('FILM EFFECTS RESET returns NEGATIVE to OFF with every effect', values('m58-n-reset') == [0] * 18)
    if 'm58-n-keep-b' in runs:
        check('NEGATIVE survives power-off and a cold boot', values('m58-n-keep-b')[17] == 1)

    # ---------------- ULTRAFINE core ----------------
    ultra = {}
    for run in [r for r in runs if r.startswith('m58-u-')] + ['m58-j-fine-chart', 'm58-j-normal-chart', 'm58-j-fine-noise',
                                                                'm58-j-normal-noise', 'm58-j-fineraw-chart', 'm58-j-fineraw-noise']:
        f = jpeg(run)
        if not f:
            continue
        data = f.read_bytes()
        t = dqt(data)
        entry = dict(bytes=len(data), dqt_all_ones=bool(t) and all(set(v) == {1} for v in t.values()),
                     dqt_first=[v[:8] for _, v in sorted(t.items())], sampling=sampling(data), scales=retry_scales(run))
        if run.startswith('m58-u-'):
            entry['words'] = quality_words(run)
        raws = sorted((RUNS / run).glob('DSCF*.RAF'))
        if raws:
            p = raf_parts(raws[-1])['preview']
            entry['raf_preview_dqt_all_ones'] = all(set(v) == {1} for v in dqt(p).values())
            entry['raf_preview_bytes'] = len(p)
        ultra[run] = entry
    out['ultra'] = ultra
    for run in ('m58-u-fine-every', 'm58-u-ultra-every'):
        if run in ultra:
            check(f'{run}: every effect and FILM BORDERS, then the encode ({ultra[run]["bytes"]} bytes)', jpeg(run) is not None)
    if 'm58-u-off-chart' in ultra:
        check('ULTRA mode 0: the JPEG is byte-identical to the M58 stock FINE trace (m58-j-fine-chart)',
              file_hash(jpeg('m58-u-off-chart')) == file_hash(jpeg('m58-j-fine-chart')))
    for run, e in ultra.items():
        if run.startswith('m58-u-ultra'):
            w = e['words']
            fits = e['dqt_all_ones']
            check(f'{run}: armed once, tables written {w["written"]}, refused {w["refused"]}; saved JPEG '
                  f'{"all-ones (first encode fit)" if fits else "stock-retried tables (first encode overflowed)"}, {e["bytes"]} bytes',
                  w['armed'] >= 1 and w['refused'] == 0 and w['written'] == 1)
            if 'raf_preview_dqt_all_ones' in e:
                check(f'{run}: the RAF preview keeps stock tables', not e['raf_preview_dqt_all_ones'])
    for run, base in (('m58-u-ultraraw-chart', 'm58-j-fineraw-chart'), ('m58-u-ultraraw-noise', 'm58-j-fineraw-noise')):
        if run in ultra and base in ultra:
            check(f'{run}: RAF sensor data identical to {base}', cfa(run) is not None and cfa(run) == cfa(base))

    # ---------------- ULTRAFINE native (IMAGE QUALITY's own picker) ----------------
    native = {}
    for run in [r for r in runs if r.startswith('m58-q-')]:
        f = jpeg(run)
        data = f.read_bytes() if f else b''
        t = dqt(data) if data else {}
        native[run] = dict(words=quality_words(run), bytes=len(data), dqt_all_ones=bool(t) and all(set(v) == {1} for v in t.values()),
                           shots=sorted(p.name for p in (RUNS / run).glob('*.png')))
    out['native'] = native
    if 'm58-q-page' in native:
        check('IMAGE QUALITY picker shown with its added choices (screenshots kept)', len(native['m58-q-page']['shots']) >= 4)
    for run, base in (('m58-q-ultra-chart', 'm58-u-ultra-chart'), ('m58-q-ultra-noise', 'm58-u-ultra-noise')):
        if run in native and base in ultra:
            w = native[run]['words']
            check(f'{run}: ULTRAFINE chosen in the picker sets the mode; pixels, tables and size equal the core run {base} '
                  '(only the EXIF time differs: the picker takes longer)',
                  w['mode'] == 1 and w['written'] == 1 and w['refused'] == 0 and digest(run) == digest(base) and
                  dqt(jpeg(run).read_bytes()) == dqt(jpeg(base).read_bytes()) and native[run]['bytes'] == ultra[base]['bytes'])
    if 'm58-q-ultraraw-chart' in native:
        w = native['m58-q-ultraraw-chart']['words']
        check('m58-q-ultraraw-chart: ULTRAFINE+RAW: mode set, tables written, RAF sensor data identical to FINE+RAW',
              w['mode'] == 1 and w['written'] == 1 and cfa('m58-q-ultraraw-chart') == cfa('m58-j-fineraw-chart'))
    if 'm58-q-ultra-normal' in native:
        check('m58-q-ultra-normal: NORMAL from the picker clears the mode; pixels and tables equal stock NORMAL (m58-j-normal-chart)',
              native['m58-q-ultra-normal']['words']['mode'] == 0 and digest('m58-q-ultra-normal') == digest('m58-j-normal-chart') and
              dqt(jpeg('m58-q-ultra-normal').read_bytes()) == dqt(jpeg('m58-j-normal-chart').read_bytes()))
    if 'm58-q-ultra-c1' in native:
        check('m58-q-ultra-c1: recalling C1 keeps the global ULTRAFINE mode', native['m58-q-ultra-c1']['words']['mode'] == 1)
    if 'm58-q-keep-b' in native:
        check('m58-q-keep-b: ULTRAFINE survives power-off and a cold boot (format 3 header word)',
              native['m58-q-keep-b']['words']['mode'] == 1)

    out['checks'] = [dict(name=n, ok=ok) for n, ok in checks]
    out['passed'], out['total'] = sum(ok for _, ok in checks), len(checks)
    for n, ok in checks:
        print('PASS' if ok else 'FAIL', n)
    print(f"{out['passed']}/{out['total']}")
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, default=str) + '\n')


if __name__ == '__main__':
    main()
