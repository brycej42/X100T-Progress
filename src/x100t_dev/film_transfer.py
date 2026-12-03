# SPDX-License-Identifier: GPL-2.0-or-later
"""M52: X100VI films carried onto X100T relative to PROVIA (X100T_M52_CALIBRATION.md).

The four X100VI-only films (ETERNA, Bleach Bypass, Nostalgic Neg., REALA ACE) were ported directly: X100VI's matrix,
chroma and tone curve as numbers. Each of those carries X100VI's own sensor and input-range correction, which X100VI's
PROVIA also carries. This module keeps each film's relation to X100VI PROVIA and applies it to X100T PROVIA instead:

- tone: film_curve(provia_vi^-1(provia_t(x))), the mapping acros_recipes.tone() already uses for ACROS;
- matrix: film * inverse(provia_vi) * provia_t (x100vi_films.relative_matrix);
- chroma: the same on the 2x2 chroma matrix, in builder order.

Luma bands and the gain source are kept as ported. Evidence for the method (reports/m52-prov/transfer-method.json): the
same transfer applied to the five films both bodies ship (ASTIA, Velvia, PRO Neg. Std, PRO Neg. Hi, Classic Chrome)
reproduces X100T's own stock versions far more closely than the direct port, in the film-stage model. It is still an
approximation: no X100VI or X100T photograph was compared, and stages X100T lacks stay lost (x100vi_films.LOSSES).
"""
import json

import numpy as np

from . import acros_recipes, stock_film_model, x100vi_films
from .stock_image import load

# X100VI film enum -> provenance profile enum on X100T (film_processing_mod).
RELATIVE = {18: 14, 20: 16, 21: 17, 22: 18}
SHARED = {'ASTIA': 1, 'Velvia': 3, 'PRO Neg. Std': 11, 'PRO Neg. Hi': 12, 'Classic Chrome': 13}


class _Target(dict):
    def __init__(self, function):
        super().__init__(segment_exponents=[3, 3, 4, 5, 6, 6, 6, 7, 6, 6])
        self.function = function


def _context():
    engine = json.loads(x100vi_films.ENGINE.read_text())
    stock = stock_film_model.extract(load('x100t-111'), acros_recipes.CFG)
    provia_t = stock['curves'][1]
    return engine, stock, dict(segments=provia_t['segment_log2'], points=provia_t['points'])


def relative_tone(curve_ids, engine=None, provia_t=None, generator=None):
    """Jake's fit() over the film's curves, each composed as film(provia_vi^-1(provia_t(x)))."""
    if engine is None:
        engine, _, provia_t = _context()
    generator = generator or x100vi_films.generator()
    evaluate = generator.evaluate
    provia_vi = engine['curves'][1]
    targets = []
    for index in curve_ids:
        curve = engine['curves'][index]
        targets.append(_Target(lambda x, c=curve: evaluate(c, acros_recipes.inverse(evaluate, provia_vi, evaluate(provia_t, x)))))
    generator.evaluate = lambda c, x: c.function(x) if isinstance(c, _Target) else evaluate(c, x)
    try:
        return generator.fit(targets)
    finally:
        generator.evaluate = evaluate


def relative_chroma(chroma, provia_vi, provia_t):
    as_matrix = lambda values: np.array(values, float).reshape(2, 2)
    result = as_matrix(chroma) @ np.linalg.inv(as_matrix(provia_vi)) @ as_matrix(provia_t)
    return [int(round(v)) for v in result.ravel()]


def transfer(film, engine, stock, provia_t, generator=None):
    """matrix, chroma, segments and points of one X100VI film enum, relative to PROVIA."""
    source = engine['films'][film]
    provia_vi, provia_x = engine['films'][0], stock['film_sims'][0]
    ids = source['tone'][0]['curve_ids_by_remap_slot'][0]
    tone = relative_tone(ids, engine, provia_t, generator)
    return dict(matrix=x100vi_films.relative_matrix(source['colour_matrix']['coefficients']['q10'],
                                                    provia_vi['colour_matrix']['coefficients']['q10'], provia_x['color_matrix']['q10']),
                chroma=relative_chroma(source['chroma_matrix']['coefficients']['q10_builder_order'],
                                       provia_vi['chroma_matrix']['coefficients']['q10_builder_order'], provia_x['chroma_matrix']['q10']),
                segments=tone['segments'], points=tone['points'], curve_ids=list(ids))


def apply(profiles):
    """The adapter's profiles with the four X100VI-only films replaced by their relative transfer. Others unchanged."""
    engine, stock, provia_t = _context()
    out = []
    for profile in profiles:
        source = profile.get('source_enum')
        if source in RELATIVE and RELATIVE[source] == profile['enum']:
            moved = transfer(source, engine, stock, provia_t)
            profile = dict(profile, matrix=moved['matrix'], chroma=moved['chroma'], segments=moved['segments'],
                           points=moved['points'], transfer='relative to PROVIA (M52)')
        out.append(profile)
    return out
