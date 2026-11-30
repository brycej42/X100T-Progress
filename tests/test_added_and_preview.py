# SPDX-License-Identifier: GPL-2.0-or-later
from pathlib import Path

import numpy as np
from emulator import film_stage

from x100t_dev import added_films, framing_preview, stock_film_model as model

REPORTS = Path(__file__).resolve().parents[1] / 'reports'


def test_classic_negative_round_trips_through_the_film_word_layout():
    film = next(item for item in added_films.load() if item.slug == 'classic-neg')
    decoded = film_stage.decode(model.observed_words()[0] | film.words)
    assert len(decoded['curve_points']) == 28
    assert [value for row in decoded['matrix_q10'] for value in row] == \
        [1477, -628, 175, -88, 1081, 31, 162, -429, 1291]


def test_classic_negative_uses_only_words_stock_x100t_writes():
    film = next(item for item in added_films.load() if item.slug == 'classic-neg')
    stock = model.film_words(
        dict(color_matrix=dict(q10=[1024, 0, 0, 0, 1024, 0, 0, 0, 1024]), chroma_matrix=dict(q10=[1024, 0, 0, 1024]),
             tone_curve_selectors={0: dict(curve_a_by_dr_slot=[1, 1])},
             luma_band_preset=dict(u16=[0] * 10, bytes=[0, 0, 0, 0])),
        {1: dict(segment_log2=[0] * 9, points=[0] * 28)})
    assert set(film.words) < set(stock)


def test_added_film_status_is_never_exact():
    assert all('exact' not in film.status for film in added_films.load())


def test_classic_negative_renders_on_the_model():
    film = next(item for item in added_films.load() if item.slug == 'classic-neg')
    y, cb, cr = film_stage.render(model.observed_words()[0] | film.words, np.array([[[900.0, 300.0, 200.0]]]))
    assert np.isfinite(y).all() and np.isfinite(cb).all() and np.isfinite(cr).all()


def test_spiral_geometry_comes_from_the_fujimod_library_and_fits_the_frame(tmp_path):
    source = REPORTS / 'menu-run-1/00-rec.png'
    points = framing_preview.compose(source, tmp_path / 'preview.png')
    assert len(points) > 20
    assert all(0 <= x <= 719 and 0 <= y <= 479 for x, y in points)
    assert (tmp_path / 'preview.png').stat().st_size > 1000
