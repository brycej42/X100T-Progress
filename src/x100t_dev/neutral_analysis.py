# SPDX-License-Identifier: GPL-2.0-or-later
"""Why Neutral is dark: fit scene values under PROVIA, then predict Neutral.

For each of the 12 patches, search the scene linear value whose model output matches
the PROVIA JPEG, and develop that same scene with Neutral's words. If the prediction
matches the Neutral JPEG, the parameters alone explain the output. Model only: it says
nothing about real camera output, and clipped PROVIA channels constrain the fit poorly.
"""
import json
from pathlib import Path

from emulator import film_stage
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
FINAL = ROOT / '.tools/x100t-dev/reports/film-processing/final2'
OUTPUT = ROOT / '.tools/x100t-dev/reports/film-processing/neutral-analysis.json'
STEPS = 3


def words(table):
    return {int(k, 16): int(v, 16) for k, v in table.items()}


def rgb(registers, values):
    """JFIF RGB from develop() for 14-bit values (..., 3)."""
    y, cb, cr = film_stage.develop(registers, values)
    y, cb, cr = (np.asarray(v, float) for v in (y, cb, cr))
    r = y + 1.402 * (cr - 128)
    g = y - 0.344136 * (cb - 128) - 0.714136 * (cr - 128)
    b = y + 1.772 * (cb - 128)
    return np.clip(np.stack([r, g, b], -1), 0, 255)


def fit(registers, target):
    """Scene value whose model RGB is closest to target, by coarse-to-fine grid."""
    centre, span = np.array([1500.0] * 3), 1500.0
    for _ in range(9):
        axis = np.linspace(-span, span, 11)
        grid = np.stack(np.meshgrid(axis, axis, axis, indexing='ij'), -1).reshape(-1, 3) + centre
        grid = np.clip(grid, 0, 16383)
        error = ((rgb(registers, np.round(grid).astype(np.int64)) - target) ** 2).sum(-1)
        centre = grid[int(error.argmin())]
        span /= 2.5
    return np.round(centre).astype(np.int64), float(np.sqrt(error.min()))


def tone_curve(registers):
    lut = film_stage.curve_lut(film_stage.decode(registers))
    return {str(x): int(lut[x]) >> 6 for x in (64, 128, 256, 512, 1024, 2048, 3072, 4095)}


def analyze():
    run = json.loads((FINAL / 'film-19/run.json').read_text())
    provia, neutral = words(run['provia_words']), words(run['selected_words'])
    source = np.asarray(run['provia_photo']['patches'], float)
    observed = np.asarray(run['selected_photo']['patches'], float)
    rows = []
    for index, target in enumerate(source):
        scene, residual = fit(provia, target)
        predicted = rgb(neutral, scene)
        rows.append(dict(patch=index, provia=target.tolist(), scene_14bit=scene.tolist(), fit_error=round(residual, 2),
                         predicted_neutral=predicted.round(2).tolist(), observed_neutral=observed[index].tolist()))
    predicted = np.asarray([row['predicted_neutral'] for row in rows])
    good = [row['patch'] for row in rows if row['fit_error'] < 3]
    return dict(rows=rows, well_fitted=good, mean_abs_error=round(float(abs(predicted - observed)[good].mean()), 3),
                provia_curve=tone_curve(provia), neutral_curve=tone_curve(neutral),
                provia_mean=round(float(source.mean()), 2), neutral_mean=round(float(observed.mean()), 2),
                predicted_mean=round(float(predicted.mean()), 2))


def main():
    result = analyze()
    OUTPUT.write_text(json.dumps(result, indent=1))
    for row in result['rows']:
        print(row['patch'], row['provia'], 'fit', row['fit_error'], 'pred', row['predicted_neutral'], 'obs', row['observed_neutral'])
    print({k: v for k, v in result.items() if k != 'rows'})


if __name__ == '__main__':
    main()
