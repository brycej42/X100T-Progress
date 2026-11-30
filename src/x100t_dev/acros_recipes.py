# SPDX-License-Identifier: GPL-2.0-or-later
"""ACROS tone prototypes for X100T, built from X100T's own monochrome filters. Not an exact ACROS port.

Each recipe keeps the adapter's color path: zero chroma gives monochrome, the matrix is X100T's stock
monochrome or filter matrix, and the tone comes from X100VI curve 8 (see tone()). The stock filter field
at +0x114 of a monochrome context is never used, because these contexts stay in processing index 0
and the field holds only the adapter's native value.

Omitted: ACROS grain and any X100VI stage this processor lacks. No ACROS reference image has been
compared, so the tone is a derived prototype.
"""
import json

from . import stock_film_model, x100vi_films
from .stock_image import ROOT, load

CFG = ROOT / '.tools/x100t-dev/reports/cfg-defaults-x100t-300M.bin'
ACROS_CURVE = 8
PROVIA_CURVE = 1
FIRST = 20
# Native value, display name, stock X100T film whose matrix it uses.
FILMS = ((FIRST, 'ACROS', 7), (FIRST + 1, 'ACROS + Ye', 9), (FIRST + 2, 'ACROS + R', 8), (FIRST + 3, 'ACROS + G', 10))
NEUTRAL_BANDS = dict(bounds=[0, 0, 0, 0], corrections=[0] * 5, gains=[254] * 5)


class Target(dict):
    """A callable tone target that Jake's fit() accepts in place of a stored curve."""

    def __init__(self, function):
        super().__init__(segment_exponents=[3, 3, 4, 5, 6, 6, 6, 7, 6, 6])
        self.function = function


def inverse(evaluate, curve, value):
    low, high = 0.0, 1.0
    for _ in range(40):
        middle = (low + high) / 2
        if evaluate(curve, middle) < value:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def tone():
    """X100VI's ACROS against its PROVIA curve, carried onto X100T's PROVIA curve.

    X100VI curves include a toe for that camera's input range, so curve 8 used directly lifts
    X100T blacks. This keeps the relationship between the two curves instead, the same idea as
    the toe remap in Jake's Classic Negative calibration.
    """
    generator = x100vi_films.generator()
    engine = json.loads(x100vi_films.ENGINE.read_text())
    acros, provia = engine['curves'][ACROS_CURVE], engine['curves'][PROVIA_CURVE]
    extracted = stock_film_model.extract(load('x100t-111'), CFG)['curves'][PROVIA_CURVE]
    local = dict(segments=extracted['segment_log2'], points=extracted['points'])
    evaluate = generator.evaluate

    def mapped(x):
        return evaluate(acros, inverse(evaluate, provia, evaluate(local, x)))

    generator.evaluate = lambda curve, x: curve.function(x) if isinstance(curve, Target) else evaluate(curve, x)
    target = Target(mapped)
    return generator.fit([target, target, target])


def direct_tone():
    """Curve 8 unchanged, kept to measure what the mapping changes."""
    engine = json.loads(x100vi_films.ENGINE.read_text())
    curve = engine['curves'][ACROS_CURVE]
    return x100vi_films.generator().fit([curve, curve, curve])


def stock_matrices():
    films = stock_film_model.extract(load('x100t-111'), CFG)['film_sims']
    return {film['fsim']: film['color_matrix']['q10'] for film in films}


def recipes():
    fitted, matrices = tone(), stock_matrices()
    return [dict(name=name, enum=value, source_enum=source, source_curve_ids=[ACROS_CURVE], matrix=matrices[source],
                 chroma=[0, 0, 0, 0], gain_source=0, segments=fitted['segments'], points=fitted['points'], **NEUTRAL_BANDS)
            for value, name, source in FILMS]
