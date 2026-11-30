# SPDX-License-Identifier: GPL-2.0-or-later
"""Evaluate the X70 added-film recipes against X100T's verified film word layout.

Host-side software model only. No added film runs in X100T firmware here.
"""
from dataclasses import dataclass
import json

from emulator import film_stage

from .stock_image import ROOT

CALIBRATED = ROOT / 'decomp/mods/lib/films/calibrated_films.json'
GENERATED_FROM_X100VI = ('eterna', 'bleach-bypass', 'nostalgic-neg', 'reala-ace')


@dataclass(frozen=True)
class AddedFilm:
    slug: str
    label: str
    status: str
    words: dict


def load():
    films = json.loads(CALIBRATED.read_text())['films']
    return [AddedFilm(film['slug'], film['label'], 'calibrated-on-x70, unverified-on-x100t', words(film))
            for film in films]


def words(film):
    """Matrix, curve and chroma words. The record holds no luma bands, so those stay the base film's."""
    matrix = film['matrix']
    encoded = film_stage.encode([matrix[0:3], matrix[3:6], matrix[6:9]], film['segments'], film['points'],
                                film['chroma'], [0, 0, 0, 0], [(0, 0)] * 5)
    return {offset: value for offset, value in encoded.items() if offset < 0x640}
