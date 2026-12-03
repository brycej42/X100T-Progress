# SPDX-License-Identifier: GPL-2.0-or-later
"""M55 evidence checks (X100T_M55_NATIVE_LIGHT_LEAKS.md, X100T_M55_IMAGE_QUALITY.md): native LIGHT LEAKS through the FILM
EFFECTS > LIGHT LEAKS page, against the diagnostic override and M54; recipes, SAVE, RESET, C1, restart, sizes, RAW+JPEG,
the 18 combinations and the PLAYBACK tabs. Emulator evidence only. Usage: python reports/m55_tools/check.py [--json OUT]"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.raw import raf_parts  # noqa: E402
from m50_tools.check import card_files  # noqa: E402

RUNS = DEV / 'reports/custom-run'
SIZES = [(4896, 3264), (4896, 2760), (3264, 3264), (3456, 2304), (3456, 1944), (2304, 2304), (2496, 1664), (2496, 1408), (1664, 1664)]


def report(run):
    path = RUNS / run / 'run.json'
    return json.loads(path.read_text()) if path.exists() else None


def jpegs(run):
    return sorted((RUNS / run).glob('DSCF*.JPG'))


def pixels(run, index=-1):
    files = jpegs(run)
    return hashlib.sha256(np.asarray(Image.open(files[index]).convert('YCbCr')).tobytes()).hexdigest() if files else None


def values(run):
    return list(struct.unpack('<11I', bytes.fromhex(report(run)['peek']['0x5f0500'])[:44]))


def leak_report(run):
    return list(struct.unpack('<16I', bytes.fromhex(report(run)['peek']['0x5f01c0'])))[8:]


def cfa(run):
    raws = sorted((RUNS / run).glob('DSCF*.RAF'))
    return hashlib.sha256(raf_parts(raws[-1])['cfa_data']).hexdigest() if raws else None


def passes(run):
    p = (report(run) or {}).get('passes') or []
    return p[0]['end_instructions'] - p[0]['start_instructions'] if p else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    import x100t_dev  # noqa: F401  (card files)
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    runs = [p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith('m55-')]
    failed = sorted(r for r in runs if (report(r) or {'failure': 'no report'}).get('failure'))
    out['failed'] = failed
    check('no M55 run failed (attempts excluded)', not failed)
    # ---- native settings reach the pass ----
    for name, want in (('m55-n-off', (0, 0, 0)), ('m55-n-strong-warm', (2, 0, 0)), ('m55-n-subtle-red', (1, 1, 0)),
                       ('m55-n-strong-rainbow-expired', (2, 2, 1)), ('m55-n-expired', (0, 0, 1))):
        vals, word = values(name)[8:], leak_report(name)[0]
        out.setdefault('native', {})[name] = dict(values=vals, word=hex(word))
        check(f'{name}: page values {want} reach the pass (word {want[0] | want[1] << 4 | want[2] << 8:#x}, no override)',
              tuple(vals) == want and word == (want[0] | want[1] << 4 | want[2] << 8))
    check('native OFF = M54 effects-off chart (pixel-identical)', pixels('m55-n-off') == pixels('m54-l-off'))
    check('native = M54 test control: STRONG WARM, STRONG RAINBOW + EXPIRED equal the override at the same seed',
          pixels('m55-n-strong-warm') == pixels('m54-l-strong-warm') and pixels('m55-n-strong-rainbow-expired') == pixels('m55-c-221'))
    check('native = override: SUBTLE RED, EXPIRED', pixels('m55-n-subtle-red') == pixels('m55-c-110') and pixels('m55-n-expired') == pixels('m55-c-001'))
    # ---- 18 combinations ----
    combos = {f'{a}{b}{c}': pixels(f'm55-c-{a}{b}{c}') for a in range(3) for b in range(3) for c in range(2)}
    out['combos'] = {k: v[:12] if v else None for k, v in combos.items()}
    check('combinations: LEAKS OFF ignores COLOR (000 = 010 = 020; 001 = 011 = 021)',
          combos['000'] == combos['010'] == combos['020'] and combos['001'] == combos['011'] == combos['021'])
    check('combinations: LEAKS OFF, EXPIRED OFF = effects-off', combos['000'] == pixels('m55-n-off'))
    check('combinations: 14 distinct images of 18 (OFF with and without EXPIRED, then 12 lit settings, each its own)', len(set(combos.values())) == 2 + 12)
    # ---- scene, films, every effect ----
    check('scene: PROVIA, ETERNA, ACROS and every effect + leaks ran', all(report(r) and not report(r)['failure'] for r in
          ('m55-n-scene-provia', 'm55-n-scene-eterna', 'm55-n-scene-acros', 'm55-n-scene-every')))
    acros = np.asarray(Image.open(jpegs('m55-n-scene-acros')[-1]).convert('YCbCr')).astype(int)
    check('ACROS + STRONG + EXPIRED stays monochrome (chroma 128 +-1)', np.abs(acros[..., 1:] - 128).max() <= 1)
    # ---- recipes, save, reset, C1, restart ----
    check('recipe with light_leaks keys (strong, warm, on) = the same chosen on the page (pixels)',
          pixels('m55-n-recipe') == pixels('m55-n-manual-provia') and values('m55-n-recipe')[8:] == [2, 0, 1])
    lib = struct.unpack('<16I', bytes.fromhex(report('m55-n-recipe')['peek']['0x5f2600']))
    out['recipe_library'] = dict(loaded=lib[1], rows=lib[12])
    check('a recipe with an invalid light_leaks value is refused whole (one of two listed)', lib[12] == 1)
    saved = {k.split('FUJIMOD/')[-1]: v for k, v in (card_files('m55-n-save') or {}).items() if '/RECIPES/REC' in k}
    text = next(iter(saved.values()), b'')
    text = text.decode() if isinstance(text, (bytes, bytearray)) else text
    out['saved_recipe'] = text
    check('SAVE CURRENT SETTINGS writes light_leaks subtle, rainbow, off', '"light_leaks": "subtle"' in text and
          '"light_leaks_color": "rainbow"' in text and '"light_leaks_expired": "off"' in text)
    check('FILM EFFECTS RESET returns all eleven values to 0 (LEAKS OFF, COLOR WARM, EXPIRED OFF) and the shot = effects-off',
          values('m55-n-reset') == [0] * 11 and pixels('m55-n-reset') == pixels('m55-n-off'))
    check('C1 saved with STRONG RED ON, recalled after OFF = chosen by hand', values('m55-n-c1')[8:] == [2, 1, 1]
          and pixels('m55-n-c1') == pixels('m55-n-manual-c1'))
    keep = report('m55-n-keep')
    check('restart: media saved after stock power-off; cold boot keeps STRONG RAINBOW ON (values and shot)',
          keep.get('save_point') == 'after stock power-off' and values('m55-n-keep-b')[8:] == [2, 2, 1]
          and pixels('m55-n-keep-b') == pixels('m55-n-keep'))
    # ---- sizes and RAW ----
    out['sizes'] = {}
    for k in range(1, 9):
        im = Image.open(jpegs(f'm55-n-size{k}')[-1])
        out['sizes'][k] = dict(size=list(im.size), leaks=leak_report(f'm55-n-size{k}')[1])
        check(f'size {k}: {SIZES[k][0]}x{SIZES[k][1]} with LIGHT LEAKS', tuple(im.size) == SIZES[k])
    check('RAW+JPEG L 3:2: CFA identical with leaks on and off', cfa('m55-n-raw-l32') and cfa('m55-n-raw-l32') == cfa('m55-n-raw-l32-off'))
    check('RAW+JPEG S 1:1: CFA identical to L 3:2 (sensor data untouched)', cfa('m55-n-raw-s11') == cfa('m55-n-raw-l32-off'))
    s11 = Image.open(jpegs('m55-n-raw-s11')[-1])
    check('RAW+JPEG S 1:1: JPEG 1664x1664', s11.size == (1664, 1664))
    # ---- PLAYBACK tabs ----
    play = report('m55-n-playback').get('cursors') or []
    out['playback_cursors'] = play
    check('PLAYBACK menu: tab cursor reaches its tabs (6-8) and SET-UP (9-11)', {6, 7, 8} <= set(play) and {9, 10, 11} <= set(play))
    # ---- memory and cost ----
    image = report('m55-n-off')['code_bytes']
    out['memory'] = dict(mod_image=image, m54=313060, cost=image - 313060)
    check('memory: image within its region, headroom >= 10,000', 0x50000 - image >= 10000)
    out['cost'] = {r: passes(r) for r in ('m55-n-off', 'm55-n-strong-warm', 'm55-n-expired', 'm55-n-strong-rainbow-expired',
                                          'm55-n-scene-every-off', 'm55-n-scene-every')}
    for name, passed in checks:
        print('PASS' if passed else 'FAIL', name)
    out['checks'] = dict(checks)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
    return 0 if all(p for _, p in checks) else 1


if __name__ == '__main__':
    sys.exit(main())
