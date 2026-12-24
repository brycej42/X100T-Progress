# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track F (X100T_M81_SMOOTH_SKIN.md): measures the SMOOTH SKIN runs (skin_runs.py). Decodes each JPEG to Y, Cb,
Cr; applies upstream's bit-exact numpy model (adapted/upstream-m81/smooth-skin/tests/smooth_skin_model.py, unchanged)
to the host plane; reports, per level: PSNR of the camera JPEG's luma against the model's output and against the
unsmoothed plane; the fine-texture standard deviation (luma minus its 9x9 box mean) in each skin field; the dark
block's edge step; the line pairs' amplitude; and the largest chroma difference against OFF.
    python reports/m81_tools/skin_measure.py [RUN_PREFIX]   -> reports/m81-prov/skin/measure.json"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'adapted/upstream-m81/smooth-skin/tests')]
import smooth_skin_model as model  # noqa: E402
from x100t_dev.plane_probe import HEIGHT, WIDTH  # noqa: E402
from x100t_dev.still_effects import PITCH  # noqa: E402

PROV = DEV / 'reports/m81-prov/skin'


def ycc(path):
    im = Image.open(path)
    im.draft('YCbCr', None)
    return np.asarray(im.convert('YCbCr')).astype(np.float64)


def box(a, r):
    k = 2 * r + 1
    c = np.pad(np.pad(a, r, mode='edge').cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    h, w = a.shape
    return (c[k:k + h, k:k + w] - c[:h, k:k + w] - c[k:k + h, :w] + c[:h, :w]) / (k * k)


def psnr(a, b):
    m = np.mean((a - b) ** 2)
    return round(float(10 * np.log10(255 ** 2 / m)), 2) if m else 99.0


def stats(y):
    hp = y - box(y, 4)
    q = HEIGHT // 4
    out = {f'texture_sd_field{i}': round(float(hp[i * q + 64:(i + 1) * q - 64, 64:WIDTH // 3 - 64].std()), 3) for i in range(3)}
    r0, r1, c = HEIGHT // 8, 3 * HEIGHT // 8, WIDTH // 3
    rows = slice(r0 + 100, r1 - 100)
    out['edge_step'] = round(float(y[rows, c - 12:c - 4].mean() - y[rows, c + 4:c + 12].mean()), 2)
    lp = y[3 * HEIGHT // 4 + 64:HEIGHT - 64, WIDTH // 2 + 16:WIDTH // 2 + 584]
    out['line_pair_amplitude'] = round(float(lp.max(1).mean() - lp.min(1).mean()), 2)
    return out


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else 'm81-skin'
    rows = np.frombuffer((PROV / 'plane-skin.bin').read_bytes(), np.uint8).reshape(HEIGHT, PITCH)
    packed = rows[:, :WIDTH * 2].reshape(HEIGHT, WIDTH // 2, 4)
    luma = packed[:, :, :2].reshape(HEIGHT, WIDTH)
    expected = {'off': luma.astype(np.float64)}
    for level, name in (('WEAK', 'weak'), ('STRONG', 'strong')):
        cache = PROV / f'model-{name}.npy'
        if not cache.exists():
            np.save(cache, model.apply_luma(luma, level))
        expected[name] = np.load(cache).astype(np.float64)
    result = {'plane': str(PROV / 'plane-skin.bin'), 'model_vs_input': {n: psnr(expected[n], expected['off']) for n in ('weak', 'strong')},
              'model': {n: stats(expected[n]) for n in expected}, 'runs': {}}
    base = None
    for name in ('off', 'weak', 'strong'):
        jpg = DEV / 'reports/custom-run' / f'{prefix}-{name}' / 'DSCF0001.JPG'
        if not jpg.exists():
            continue
        img = ycc(jpg)
        if img.shape[:2] != (HEIGHT, WIDTH):
            result['runs'][name] = {'size': list(img.shape[:2])}
            continue
        y = img[:, :, 0]
        r = {'psnr_vs_' + n: psnr(y, expected[n]) for n in expected}
        # the encoder path maps the plane's luma through a gain and offset; fit them on OFF's model (the plane) once
        # per run and compare against each model after the same mapping
        a, b = np.polyfit(expected['off'][::7, ::7].ravel(), y[::7, ::7].ravel(), 1)
        r['luma_map'] = [round(float(a), 5), round(float(b), 3)]
        r.update({'mapped_psnr_vs_' + n: psnr(y, a * expected[n] + b) for n in expected})
        # fields 0 and 1 (texture sd 3 and 6), where FINE JPEG keeps the plane within a few levels; the sd-12 field
        # and the 2 px line pairs carry JPEG quantization error larger than the effect
        f = (slice(64, HEIGHT // 2 - 64), slice(64, WIDTH - 64))
        r.update({'fields01_psnr_vs_' + n: psnr(y[f], expected[n][f]) for n in expected})
        r.update(stats(y))
        if name == 'off':
            base = img
        elif base is not None:
            r['chroma_max_abs_diff_vs_off'] = float(np.abs(img[:, :, 1:] - base[:, :, 1:]).max())
            r['chroma_mean_abs_diff_vs_off'] = round(float(np.abs(img[:, :, 1:] - base[:, :, 1:]).mean()), 4)
        result['runs'][name] = r
    PROV.mkdir(parents=True, exist_ok=True)
    (PROV / f'measure-{prefix}.json').write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
