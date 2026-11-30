# SPDX-License-Identifier: GPL-2.0-or-later
"""X100T stock film parameters as FFF19000 words, and their rendered effect.

Film-dependent groups come from X100T 1.11 tables and the cfgdata its firmware
built on an erased emulated medium. They are stock defaults, not a camera's
factory calibration. Rendering uses the repository's live-view film_stage model.

Chroma words are floor(m * scale / 128). X100T's executed first-start state uses
128. Jake's recorded X70 words use 141; that scale depends on recorded settings
whose source is not traced. The gain table is not computed here; callers pass
recorded words.
"""
import json

from emulator import film_stage

from . import film_recipes
from .stock_image import ROOT

STOCK_CHROMA_SCALE, RECORDED_X70_CHROMA_SCALE = 128, 141
# All six recorded films select type 0, DR slot 1 (curves 1, 12, 7, 17, 22, 38).
TONE_TYPE, DR_SLOT = 0, 1
FILMS = {'PROVIA': 0, 'ASTIA': 1, 'VELVIA': 3, 'PRO NEG. STD': 11, 'PRO NEG. HI': 12, 'CLASSIC CHROME': 13}
OBSERVED = ROOT / 'research/film-simulation/stock-film-registers.json'
GAIN_TABLE_WORDS = tuple(range(0x300, 0x330, 4))


def observed_words():
    """Recorded X70 words by fsim value."""
    films = json.loads(OBSERVED.read_text())['films']
    return {int(fsim): {int(offset, 16): int(value, 16) for offset, value in words.items()}
            for fsim, words in films.items()}


def _signed11(value):
    return value - 0x800 if value & 0x400 else value


def film_words(recipe, curves, chroma_scale=STOCK_CHROMA_SCALE):
    """The matrix, curve, chroma and luma-band words of one extracted recipe."""
    q10 = recipe['color_matrix']['q10']
    chroma = recipe['chroma_matrix']['q10']
    scaled = [value * chroma_scale // 128 for value in (chroma[0], chroma[1], chroma[3], chroma[2])]
    tone = recipe["tone_curve_selectors"][TONE_TYPE]
    curve = curves[tone['curve_a_by_dr_slot'][DR_SLOT]]
    band = recipe['luma_band_preset']
    pairs = [(_signed11(band['u16'][i]), band['u16'][5 + i]) for i in range(5)]
    return film_stage.encode([q10[0:3], q10[3:6], q10[6:9]], curve['segment_log2'], curve['points'],
                             scaled, band['bytes'], pairs)


def select(extracted, name):
    """Recipe of a named stock film from extract() output."""
    return extracted['film_sims'][FILMS[name]]


def changed_words(extracted, before, after):
    """{offset: (old, new)} when the selected film changes."""
    old = film_words(select(extracted, before), extracted['curves'])
    new = film_words(select(extracted, after), extracted['curves'])
    return {offset: (old[offset], new[offset]) for offset in sorted(old) if old[offset] != new[offset]}


def render_patch(extracted, name, table_words, linear_rgb):
    """(Y, Cb, Cr) for linear camera RGB under a named film."""
    registers = dict(table_words)
    registers.update(film_words(select(extracted, name), extracted['curves']))
    return film_stage.render(registers, linear_rgb)


def extract(image, cfg_path):
    return film_recipes.recipes(image, cfg_path)
