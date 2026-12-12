# SPDX-License-Identifier: GPL-2.0-or-later
"""M58 JPEG quality measurements (X100T_M58_JPEG_QUALITY.md): NORMAL, FINE and ULTRAFINE on the chart, the noise texture and
the film scene, and with every effect: file bytes, quantization tables, chroma sampling, stock's retry scales, and
image measures on the decoded JPEGs (differences between qualities, detail energy, 8x8 block-edge steps). Crop sheets
at 3x. Read only; emulator runs from reports/custom-run. No physical-time claims.
Usage: python reports/m58_tools/quality.py [--json OUT] [--sheets DIR]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m57_tools.check import jpeg  # noqa: E402
from m58_tools.check import dqt, quality_words, retry_scales, sampling  # noqa: E402

SCENES = {
    'chart': dict(NORMAL='m58-j-normal-chart', FINE='m58-j-fine-chart', ULTRAFINE='m58-q-ultra-chart'),
    'noise': dict(NORMAL='m58-j-normal-noise', FINE='m58-j-fine-noise', ULTRAFINE='m58-q-ultra-noise'),
    'scene': dict(NORMAL='m58-u-normal-scene', FINE='m58-u-fine-scene', ULTRAFINE='m58-u-ultra-scene'),
    'every effect': dict(FINE='m58-u-fine-every', ULTRAFINE='m58-u-ultra-every'),
    'raw+jpeg chart': dict(FINE='m58-j-fineraw-chart', ULTRAFINE='m58-q-ultraraw-chart'),
    'raw+jpeg scene': dict(ULTRAFINE='m58-u-ultraraw-scene'),
}
CAPACITY = 11_985_408       # FINE's destination capacity (M58 trace)


def luma(run):
    return np.asarray(Image.open(jpeg(run)).convert('L')).astype(np.float64)


def detail(y):
    """Mean squared Laplacian: high-frequency energy kept."""
    lap = y[1:-1, 1:-1] * 4 - y[:-2, 1:-1] - y[2:, 1:-1] - y[1:-1, :-2] - y[1:-1, 2:]
    return float((lap ** 2).mean())


def blockiness(y):
    """Mean absolute step across 8x8 block edges over the mean step inside blocks (1.0: no block structure)."""
    d = np.abs(np.diff(y, axis=1))
    edge = d[:, 7::8].mean()
    inner = np.delete(d, np.s_[7::8], axis=1).mean()
    return float(edge / inner)


def measure():
    out = {}
    for scene, runs in SCENES.items():
        row = {}
        for q, run in runs.items():
            f = jpeg(run)
            if not f:
                row[q] = dict(run=run, missing=True)
                continue
            data = f.read_bytes()
            t = dqt(data)
            y = luma(run)
            row[q] = dict(run=run, bytes=len(data), capacity_fraction=round(len(data) / CAPACITY, 3),
                          dqt={str(k): v for k, v in sorted(t.items())}, dqt_sum={str(k): sum(v) for k, v in sorted(t.items())},
                          sampling=sampling(data), retry_scales=retry_scales(run), size=list(y.shape),
                          detail=round(detail(y), 2), blockiness=round(blockiness(y), 4))
            if run.startswith(('m58-q-', 'm58-u-')):
                row[q]['words'] = quality_words(run)
        base = row.get('ULTRAFINE')
        if base and not base.get('missing'):
            yu = luma(base['run'])
            for q in ('NORMAL', 'FINE'):
                if q in row and not row[q].get('missing') and row[q]['size'] == base['size']:
                    diff = luma(row[q]['run']) - yu
                    row[q]['vs_ultrafine'] = dict(mean_abs=round(float(np.abs(diff).mean()), 3),
                                                  psnr_db=round(float(10 * np.log10(255 ** 2 / max((diff ** 2).mean(), 1e-12))), 2))
        out[scene] = row
    return out


# The chart's center is a flat patch; its detailed bars are lower right.
CROPS = dict(chart=dict(box=(3300, 2050, 3492, 2178)))


def sheet(runs, path, box=(2304, 1504, 2496, 1632)):
    """Crops at 3x, NORMAL, FINE, ULTRAFINE side by side, labeled."""
    tiles = []
    for q, run in runs.items():
        f = jpeg(run)
        if f:
            crop = Image.open(f).convert('RGB').crop(box)
            tiles.append((q, crop.resize((crop.width * 3, crop.height * 3), Image.NEAREST)))
    w, h = tiles[0][1].size
    out = Image.new('RGB', (w * len(tiles) + 8 * (len(tiles) - 1), h + 28), 'white')
    draw = ImageDraw.Draw(out)
    for i, (q, tile) in enumerate(tiles):
        out.paste(tile, (i * (w + 8), 28))
        draw.text((i * (w + 8) + 4, 6), f'{q}  ({runs[q]})', fill='black')
    out.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    parser.add_argument('--sheets', type=Path)
    args = parser.parse_args()
    out = measure()
    for scene, row in out.items():
        for q, e in row.items():
            if not e.get('missing'):
                print(scene, q, e['bytes'], e['capacity_fraction'], e['dqt_sum'], e['retry_scales'], e['detail'], e['blockiness'], e.get('vs_ultrafine'))
    if args.json:
        args.json.write_text(json.dumps(out, indent=1) + '\n')
    if args.sheets:
        args.sheets.mkdir(parents=True, exist_ok=True)
        for scene in ('chart', 'noise', 'scene'):
            sheet(SCENES[scene], args.sheets / f'quality-{scene}.png', **CROPS.get(scene, {}))


if __name__ == '__main__':
    main()
