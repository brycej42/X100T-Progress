# SPDX-License-Identifier: GPL-2.0-or-later
"""Film display on every surface, named recipes and card films: real runs by native keys, checked by pixels."""
import json

import pytest

from x100t_dev import film_assets, film_menu, film_surfaces, hook_verify, still_effects, stock_image

DEV = hook_verify.ROOT / '.tools/x100t-dev'
F = DEV / 'reports/custom-run'
SURFACES = ('info', 'film row', 'picker', 'q', 'edit list', 'slot page', 'select list')


def run(name):
    return json.loads((F / name / 'run.json').read_text())


def load(path):
    return json.loads((F / path).read_text())


@pytest.fixture(scope='module')
def check():
    return json.loads((DEV / 'reports/film-surfaces/after/check.json').read_text())


def test_sweep_covers_all_twenty_films():
    assert len(film_surfaces.FILMS) == 20 and 19 not in film_surfaces.FILMS


@pytest.mark.parametrize('surface', SURFACES)
def test_no_two_films_look_alike(check, surface):
    assert check['distinct'][surface] == 20


@pytest.mark.parametrize('surface', ['info', 'q', 'edit list', 'slot page', 'select list'])
def test_stock_films_are_unchanged(check, surface):
    assert check['stock_unchanged'][surface] == 11


@pytest.mark.parametrize('surface', SURFACES)
def test_final_build_draws_the_same(check, surface):
    assert check['last_equal'][surface] == 20


def test_added_films_use_their_icon_for_the_badge():
    source = (DEV / 'src/x100t_dev/film_menu.py').read_text()
    assert 'row[VALUE_FIELD] = row[BADGE_FIELD] = self.icons[value][0]' in source


def test_hook_sites_are_stock():
    image = stock_image.load('x100t-111')
    assert image.u32(still_effects.VALUE_SITE) == __import__('struct').unpack('<I', still_effects.bl(still_effects.VALUE_SITE, still_effects.VALUE_DRAW))[0]
    for site in still_effects.ITEM_SITES:
        assert image.u32(site) == __import__('struct').unpack('<I', still_effects.bl(site, still_effects.ITEM_DRAW))[0]


def test_classic_negative_survives_fn_commit_and_cold_boot():
    first, second = run('icon-fn'), run('icon-boot')
    assert first['halt']['kind'] in ('supply-off', 'stock-halt') and first['store']['values'] == [0, 0, 0, 0, 2, 2]
    assert second['shots'][0]['modes']['fsim'] == 15 and second['photos'][-1]['bytes'] == 1162613


@pytest.mark.parametrize('slot', range(1, 8))
def test_final_build_jpegs_equal_their_references(slot):
    assert load('last.json')[f'last{slot}_vs_reference'] == 0


def test_nested_menus_keep_their_bytes_on_the_final_build():
    assert load('last.json')['nested_bytes'] == 3810074


@pytest.mark.parametrize('key', ['c1_vs_ref', 'cancel_vs_none', 'bad_vs_ref', 'missing_vs_ref', 'boot_vs_c1', 'restored_vs_film'])
def test_recipe_paths_equal_their_reference(key):
    assert load('recipes.json')[key] == 0


def test_recipe_really_changed_the_image():
    assert load('recipes.json')['c1_vs_none'] > 0


def test_recipe_status_counts_every_file():
    report = run('rec-c1')
    assert report['store']['recipe_status'][:4] == [4, 1, 3, 1] and report['store']['values'] == [1, 1, 3, 1, 2, 1]
    assert report['shots'][0]['modes']['fsim'] == 15


def test_runtime_recipe_edit_reaches_the_next_jpeg():
    assert load('recipes.json')['edited_vs_film'] > 0


@pytest.mark.parametrize('key', ['card_eterna_vs_eterna', 'card_203_vs_classic_neg', 'card_swapped_vs_runtime_edit', 'card_boot_vs_card', 'gone_vs_provia', 'recipe_vs_direct'])
def test_card_film_paths_equal_their_reference(key):
    assert load('cardfilms.json')[key] == 0


def test_card_values_follow_the_added_films():
    assert film_assets.CARD_FIRST == 24 and film_assets.CARD_COUNT == 16


def test_card_icons_differ_and_rows_stay_hidden():
    films = film_assets.with_cards(film_assets.load())
    cards = films[-4:]
    assert len({film.picker for film in cards}) == 4 and len({film.q for film in cards}) == 4
    assert not any(film.visible for film in cards) and set(film_assets.picker_order(films)) == set(film_assets.picker_order(films[:-4]))


def test_bad_card_files_are_refused():
    assert run('cf-bad')['store']['recipe_status'][4:] == [1, 2]


def test_missing_card_film_slot_is_stock_slot():
    report = run('cf-recipe-bad')
    assert report['store']['recipe_status'][2] == 1 and report['shots'][0]['modes']['fsim'] == 20 and report['store']['values'] == [0] * 6


def test_card_film_is_selected_by_recipe():
    report = run('cf-recipe')
    assert report['shots'][0]['modes']['fsim'] == 25 and report['store']['values'] == [1, 0, 3, 1, 0, 0]


@pytest.mark.parametrize('name', ['cf-200', 'cf-boot', 'cf-recipe', 'last1', 'last-nested'])
def test_all_hooks_stay_in_place(name):
    report = run(name)
    assert report['failure'] is None and report['hooks'] and all(report['hooks'].values())


@pytest.mark.parametrize('mode', ['raw', 'full'])
def test_new_sentinel_sessions_saw_no_writes(mode):
    report = json.loads((DEV / f'reports/boot/sent-{mode}/sentinel.json').read_text())
    assert report['failure'] is None
    for stage in report['stages']:
        assert stage['rows'][0]['changed_words'] == 0 and stage['rows'][1]['changed_words'] == 0
