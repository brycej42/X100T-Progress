# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 19 (X100T_M86_GRAIN.md): the mod's own grain layer, measured. Input: the RAW CONVERSION JPEGs of one RAF
(conv_runs.py's jobs m86-cv-G-*) with GRAIN off and at each ROUGHNESS and SIZE, on ETERNA and on ACROS. The layer is the
decoded luma of the grain JPEG minus the decoded luma of the same film's grain-off JPEG, so JPEG error is in it.

Per layer: standard deviation overall and by grain-off luma band; the lag-1/2/4 autocorrelation in both directions (cell
size); the share of tiles whose best match elsewhere repeats them (visible tiling: the peak of the circular
autocorrelation outside the center, 1024 x 1024 window); and the mean (a grain layer must not shift brightness).

    python reports/m86_tools/grain_metrics.py      -> reports/m86-prov/grain/metrics.json"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)

Q = DEV.parents[2] / 'm59-experimental/m60/qual80'
LAYERS = {'WEAK SMALL': ('grain-ws', 'off'), 'WEAK LARGE': ('grain-wl', 'off'), 'STRONG SMALL': ('grain-ss', 'off'),
          'STRONG LARGE': ('grain', 'off'), 'ACROS STRONG SMALL': ('acros-grain-ss', 'acros-off'),
          'ACROS STRONG LARGE': ('acros-grain', 'acros-off')}
BANDS = ((0, 32), (32, 64), (64, 96), (96, 128), (128, 160), (160, 192), (192, 224), (224, 256))


def luma(name):
    found = sorted((Q / f'm86-cv-G-{name}' / 'save0').glob('DSCF0002.JPG'))
    if not found:
        raise SystemExit(f'{name}: no converted JPEG')
    image = Image.open(found[0])
    image.draft('YCbCr', image.size)
    return np.asarray(image.convert('YCbCr'))[..., 0].astype(np.float32)


def correlation(layer, dy, dx):
    h, w = layer.shape
    a, b = layer[:h - dy, :w - dx], layer[dy:, dx:]
    return float(((a - a.mean()) * (b - b.mean())).mean() / (a.std() * b.std()))


def measure(layer, base):
    h, w = layer.shape
    window = layer[h // 2 - 512:h // 2 + 512, w // 2 - 512:w // 2 + 512]
    spectrum = np.abs(np.fft.fft2(window - window.mean())) ** 2
    auto = np.fft.ifft2(spectrum).real
    auto /= auto[0, 0]
    far = np.fft.fftshift(auto)
    far[512 - 24:512 + 25, 512 - 24:512 + 25] = 0
    at = np.unravel_index(int(np.argmax(far)), far.shape)
    bands = {}
    for low, high in BANDS:
        mask = (base >= low) & (base < high)
        bands[f'{low}-{high - 1}'] = round(float(layer[mask].std()), 3) if mask.sum() > 20000 else None
    return dict(mean=round(float(layer.mean()), 4), std=round(float(layer.std()), 3), std_by_luma=bands,
                changed=round(float((layer != 0).mean()), 4),
                correlation={f'{dy},{dx}': round(correlation(layer, dy, dx), 3) for dy, dx in ((0, 1), (1, 0), (0, 2), (2, 0), (0, 4), (4, 0), (0, 8))},
                repeat_peak=round(float(far.max()), 3), repeat_at=[int(at[0]) - 512, int(at[1]) - 512])


def main():
    out, bases = {}, {}
    for name, (run, base) in LAYERS.items():
        if base not in bases:
            bases[base] = luma(base)
        image = luma(run)
        out[name] = measure(image - bases[base], bases[base])
        print(name, json.dumps(out[name]), flush=True)
    (PROV / 'grain').mkdir(exist_ok=True)
    (PROV / 'grain/metrics.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')


if __name__ == '__main__':
    main()
