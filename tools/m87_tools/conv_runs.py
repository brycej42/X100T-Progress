# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 12 (X100T_M87_RAW_CONVERSION.md): VIGNETTE in RAW CONVERSION, on experimental build 12 (which carries the upstream
JPEG-decoder correction). Copied from M86's conv_runs.py: the same M68 scene RAF, card, route and stack peeks. Jobs go to
m60/qual80 as m87-cv-NAME; run them with m59-experimental/m87/pool.sh.

  before-strong          M86's default image, VIGNETTE STRONG: the conversion skips it (control)
  off weak medium strong the proposed image (plan-m87-photo-oz) at each grade
  chrome chrome-strong   COLOR CHROME EFFECT STRONG alone, and with VIGNETTE STRONG
  every                  M86's every effect (its VIGNETTE STRONG now applies)
  acros-strong           ACROS chosen in the conversion menu, VIGNETTE STRONG        acros-off
  then-shot, shot        HALATION STRONG + VIGNETTE STRONG: a conversion, then a photo; and the same photo with no conversion first
                         (the conversion borrows HALATION's tables, so the photo must rebuild them)

    python reports/m87_tools/conv_runs.py write | summary    (-> reports/m87-prov/conversion/summary.json)"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m65_tools.raw_matrix import D, OK, PEEKS, RAW_ORDER, words  # noqa: E402
from m66_tools.conv_effects import fxsets  # noqa: E402
from m67_tools.conv_matrix import EFFECTS as M67, FX, RAW  # noqa: E402

X = DEV.parents[2] / 'm59-experimental'
Q, SCENES, PICTURE = X / 'm60/qual80', X / 'm87/scenes', X / 'm85/scenes/framing-chart.bmp'
SOURCE = DEV / 'reports/custom-run/m52-c-raw-l32'
STACKS = 'PEEK:0xd65300:0x4e800'
ACROS, ETERNA_ROW, VIGNETTE = 20, 11, 22
HALATION = M67['halation'][0]
EVERY = {**M67['combined'][0], VIGNETTE: 3}
OLD, NEW = 'm87-prov/plan-m87-m86', 'm87-prov/plan-m87-photo-oz'
JOBS = {'before-strong': (OLD, {VIGNETTE: 3}, None), 'off': (NEW, {}, None), 'weak': (NEW, {VIGNETTE: 1}, None), 'medium': (NEW, {VIGNETTE: 2}, None),
        'strong': (NEW, {VIGNETTE: 3}, None), 'chrome': (NEW, M67['chrome'][0], None), 'chrome-strong': (NEW, {**M67['chrome'][0], VIGNETTE: 3}, None),
        'every': (NEW, EVERY, None), 'acros-off': (NEW, {}, ACROS), 'acros-strong': (NEW, {VIGNETTE: 3}, ACROS),
        'then-shot': (NEW, {**HALATION, VIGNETTE: 3}, None), 'shot': (NEW, {**HALATION, VIGNETTE: 3}, None)}


def steps(name, film):
    if name == 'shot':
        return ['R:100', 'SHOT', 'UNTILJPG:2:3000', 'R:300', FX] + PEEKS + ['SAVE']
    out = ['R:100', 'P:playback_button', 'R:50', STACKS] + PEEKS + [OK, OK, 'R:200']
    if film is not None:
        out += [D, D, OK] + [D] * RAW_ORDER.index(film) + PEEKS + [OK]
    out += ['P:quick_menu_button::4', 'WAITW:0x5f0004:1:4000', 'R:100', STACKS, FX, RAW] + PEEKS + [OK, 'UNTILJPG:2:900', STACKS, FX, RAW] + PEEKS
    if name == 'then-shot':
        out += ['R:100', 'P:playback_button', 'R:100', 'SHOT', 'UNTILJPG:3:3000', 'R:300', FX] + PEEKS
    return out + ['SAVE']


def write():
    SCENES.mkdir(parents=True, exist_ok=True)
    (PROV / 'conversion').mkdir(parents=True, exist_ok=True)
    names = []
    for key, (plan, values, film) in JOBS.items():
        name = f'm87-cv-{key}'
        if (Q / name).exists():
            print('kept', name)
            continue
        fx = PROV / 'conversion' / f'{name}-FXSETS.BIN'
        fx.write_bytes(fxsets(values))
        args = [f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()}', f'--card-file DCIM/100_FUJI/DSCF0001.RAF={(SOURCE / "DSCF0001.RAF").as_posix()}',
                f'--card-file DCIM/100_FUJI/DSCF0001.JPG={(SOURCE / "DSCF0001.JPG").as_posix()}', '--save-on-supply-off']
        files = dict(stage='G', apo='OFF', build='12', limit='3600 900', plan=plan, steps=' '.join(steps(key, film)), args=' '.join(args))
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        shutil.copyfile(PICTURE, SCENES / f'scene-{name}.bmp')
        names.append(name)
    (X / 'm87/cv.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m87/cv.txt')


def picture(folder, index=-1):
    files = sorted(p for p in folder.glob('**/*.JPG') if p.name != 'DSCF0001.JPG')
    return files[index] if len(files) >= abs(index) and files else None


def load(path):
    return np.asarray(Image.open(path).convert('RGB'), np.float32)


def rings(image, reference, bands=8):
    """Mean of image / reference luma in equal bands of the squared radius, center first (reference luma 24 to 232 only)."""
    y, x = np.mgrid[:image.shape[0], :image.shape[1]]
    h, w = image.shape[:2]
    r = ((x - (w - 1) / 2) ** 2 + (y - (h - 1) / 2) ** 2) / ((w / 2) ** 2 + (h / 2) ** 2)
    weight = np.array([.299, .587, .114], np.float32)
    a, b = image @ weight, reference @ weight
    use = (b > 24) & (b < 232)
    return [round(float(a[m].sum() / b[m].sum()), 4) for i in range(bands) for m in [use & (r >= i / bands) & (r < (i + 1) / bands)]]


def summary():
    out = {}
    for key in JOBS:
        d = Q / f'm87-cv-{key}'
        report = d / 'report.json'
        if not report.exists():
            out[key] = dict(missing=True)
            continue
        rep = json.loads(report.read_text())
        fx = [words(p['bytes']) for p in rep['peeks'] if p['address'] == '0x5f0000']
        raw = [words(p['bytes']) for p in rep['peeks'] if p['address'] == '0x5f17a0']
        files = [p for p in sorted(d.glob('**/*.JPG')) if p.name != 'DSCF0001.JPG']
        out[key] = dict(error=rep.get('error'), files=[dict(name=p.name, bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                                                            size=Image.open(p).size) for p in files],
                        passes=raw[-1][23] & 0xffff if raw else None, geometry_skips=raw[-1][23] >> 16 if raw else None,
                        lease_status=fx[-1][31] if fx else None, lease_skips=fx[-1][37] if fx else None)
    old = X / 'm60/qual80'
    pairs = {'before-strong / M86 default off': ('before-strong', old / 'm86-cv-M-off'), 'off / M86 default off': ('off', old / 'm86-cv-M-off'),
             'chrome / M86 chrome': ('chrome', old / 'm86-cv-G-chrome'),
             **{f'{k} / off': (k, Q / 'm87-cv-off') for k in ('weak', 'medium', 'strong')},
             'chrome-strong / chrome': ('chrome-strong', Q / 'm87-cv-chrome'), 'every / M86 default every': ('every', old / 'm86-cv-M-every'),
             'acros-strong / acros-off': ('acros-strong', Q / 'm87-cv-acros-off'), 'then-shot / shot': ('then-shot', Q / 'm87-cv-shot')}
    out['pairs'] = {}
    for title, (a, b) in pairs.items():
        pa, pb = picture(Q / f'm87-cv-{a}'), picture(b)
        if not pa or not pb:
            out['pairs'][title] = 'missing'
            continue
        ia, ib = load(pa), load(pb)
        if ia.shape != ib.shape:
            out['pairs'][title] = [ia.shape, ib.shape]
            continue
        d = np.abs(ia - ib)
        out['pairs'][title] = dict(max=int(d.max()), mean=round(float(d.mean()), 4), changed=round(float((d.max(axis=2) > 0).mean()), 4), rings=rings(ia, ib))
    (PROV / 'conversion/summary.json').write_bytes((json.dumps(out, indent=1, default=str) + '\n').encode())
    for k, v in out.items():
        print(k, json.dumps(v, default=str) if k != 'pairs' else json.dumps(v, indent=1))


if __name__ == '__main__':
    {'write': write, 'summary': summary}[sys.argv[1]]()
