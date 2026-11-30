# SPDX-License-Identifier: GPL-2.0-or-later
"""X100VI film recipes in X100T's verified word layout. Host software model only.

Conversion follows decomp/mods/lib/films/generate.py and calls its fit(). These are
approximations of X100VI factory inputs on an older engine: nothing here runs in
X100T firmware, and no result has been compared with a photograph from any camera.
"""
import importlib.util
import json
from pathlib import Path

from emulator import film_stage

from .stock_image import ROOT

ENGINE = Path(__file__).resolve().parents[2] / 'x100vi/film-engine.json'
TARGETS = {'ETERNA': 18, 'Bleach Bypass': 20, 'Nostalgic Neg.': 21, 'REALA ACE': 22}
# What each loses besides the curve fit, from decomp/mods/film-sims/NOTES.md.
LOSSES = {'ETERNA': 'No active extra color group',
          'Bleach Bypass': 'Active extra-color selector 7',
          'Nostalgic Neg.': 'Active extra-color selector 8; separate channel curves',
          'REALA ACE': 'Active six-row selective-color group'}


def generator():
    path = ROOT / 'decomp/mods/lib/films/generate.py'
    spec = importlib.util.spec_from_file_location('film_generate', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def recipes(fit=None):
    """Recipes for the four target films, by display name."""
    fit = fit or generator().fit
    engine = json.loads(ENGINE.read_text())
    found = {}
    for name, enum in TARGETS.items():
        film = engine['films'][enum]
        ids = film['tone'][0]['curve_ids_by_remap_slot'][0]
        if any(triplet != ids for tone in film['tone'] for triplet in tone['curve_ids_by_remap_slot']):
            raise ValueError(f'{name} needs kind or DR specific curves')
        bands = film['luma_bands'][0]
        if any(item['boundaries']['raw'] != bands['boundaries']['raw']
               or item['values']['corrections'] != bands['values']['corrections']
               or item['values']['gains_x256'] != bands['values']['gains_x256'] for item in film['luma_bands']):
            raise ValueError(f'{name} needs branch specific luma bands')
        tone = fit([engine['curves'][index] for index in ids])
        found[name] = dict(source_enum=enum, label=film['label'], curves=ids, loss=LOSSES[name],
                           matrix=film['colour_matrix']['coefficients']['q10'],
                           chroma=film['chroma_matrix']['coefficients']['q10_builder_order'],
                           bounds=bands['boundaries']['raw'], corrections=bands['values']['corrections'],
                           gains=bands['values']['gains_x256'] if bands['enabled'] else [254] * 5, **tone)
    return found


def words(recipe, chroma_scale=128):
    """FFF19000 film words. Chroma uses stock_film_model's builder-order swap and scale."""
    matrix, chroma = recipe['matrix'], recipe['chroma']
    scaled = [value * chroma_scale // 128 for value in (chroma[0], chroma[1], chroma[3], chroma[2])]
    return film_stage.encode([matrix[0:3], matrix[3:6], matrix[6:9]], recipe['segments'], recipe['points'], scaled,
                             recipe['bounds'], list(zip(recipe['corrections'], recipe['gains'])))


def relative_matrix(film, provia_source, provia_target):
    """Film look relative to PROVIA: film * inverse(source PROVIA) * target PROVIA, in Q10.

    A hypothesis: it removes X100VI's own PROVIA matrix from the film before applying
    X100T's. Row order and composition are unvalidated against any photograph.
    """
    import numpy as np
    as_matrix = lambda values: np.array(values, float).reshape(3, 3) / 1024
    result = as_matrix(film) @ np.linalg.inv(as_matrix(provia_source)) @ as_matrix(provia_target)
    return [int(round(value)) for value in (result * 1024).ravel()]


def with_relative_matrix(recipe, provia_source, provia_target):
    return dict(recipe, matrix=relative_matrix(recipe['matrix'], provia_source, provia_target))


def provia_source():
    return json.loads(ENGINE.read_text())['films'][0]['colour_matrix']['coefficients']['q10']
