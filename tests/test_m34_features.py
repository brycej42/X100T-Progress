# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 host tier: card-film recipes in the recipe editor (matching the mod's fx_card_id and loaded_card rules), their
EXIF code, and the exchange-format card built only with host tools. No camera; nothing here is a firmware change."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange as X  # noqa: E402
from x100t_dev import recipe_editor as E  # noqa: E402
from x100t_dev import recipe_exif as R  # noqa: E402

CARDS = DEV / 'reports/m34-prov/cards'


@pytest.mark.parametrize('name,card', [('202.JSN', 202), ('200.jsn', 200), ('215.JSO', 215), ('202CHROM.JSN', 202),
                                       ('2020.JSN', 202), ('202chrome.jsn', None), ('216.JSN', None), ('199.JSN', None),
                                       ('20A.JSN', None), ('202.TXT', None), ('Sepia', None), (None, None), (202, None)])
def test_card_film_names_follow_the_mod(name, card):
    assert E.card_film_id(name) == card


def test_editor_rule_matches_the_mod_source():
    src = (DEV / 'mod/x100t_fx_directory.c').read_text()
    body = re.search(r'int fx_card_id\(const char \*name, int length\)\n\{(.*?)\n\}', src, re.S).group(1)
    assert 'length < 7 || length > 12' in body and '"JSN"' in body and '"JSO"' in body and 'i < 3' in body


def test_card_film_recipe_validates_and_is_never_native():
    r = E.Recipe(name='CARD202', film_simulation='202.JSN').validate()
    assert r.capabilities()['film'] == 'emulator-mod'
    with pytest.raises(E.RecipeError, match='emulator-mod film'):
        r.validate(native_only=True)
    assert json.loads(r.dumps())['film_simulation'] == '202.JSN'


def test_unknown_names_are_still_refused():
    for bad in ('216.JSN', 'Kodachrome', '202chrome.jsn'):
        with pytest.raises(E.RecipeError, match='unknown film_simulation'):
            E.Recipe(name='x', film_simulation=bad).validate()


def test_save_refuses_a_card_film_that_is_not_on_the_card(tmp_path):
    layout = E.CardLayout(tmp_path)
    with pytest.raises(E.RecipeError, match='not on this card'):
        layout.save(3, 'CARD202.JSN', E.Recipe(name='CARD202', film_simulation='202.JSN'))
    assert not (tmp_path / 'FUJIMOD/RECIPES/CARD202.JSN').exists() and not (tmp_path / 'FUJIMOD/SETTINGS.JSN').exists()
    (tmp_path / 'FUJIMOD/FILMS').mkdir(parents=True)
    (tmp_path / 'FUJIMOD/FILMS/202.jsn').write_text('{}')
    layout.save(3, 'CARD202.JSN', E.Recipe(name='CARD202', film_simulation='202.JSN'))   # letter case aside
    assert layout.load(3).film_simulation == '202.JSN'


def test_exif_codes_card_films_by_id():
    s = R.summary(E.Recipe(name='CARD202', film_simulation='202.JSN'))
    assert s == 'FM:CARD202 C202 DR100 AWB+0+0 H+0S+0C+0Sh+0N+0'
    assert R.summary(E.Recipe(name='S', film_simulation='Sepia')).split()[1] == 'SEP'


def test_exchange_card_round_trip_is_exact():
    doc = json.loads((CARDS / 'exchange.json').read_text())
    spec = json.loads((CARDS / 'from-exchange.json').read_text())
    assert doc['films']['hidden'] == [0, 5, 202]
    assert doc['slots'] == {'c1': 'SEPIA.JSN', 'c2': 'PROVIA.JSN', 'c3': 'CARD202.JSN', 'c4': 'VELVIA.JSN', 'c5': 'CARD201.JSN'}
    assert doc['recipes']['CARD202.JSN']['film_simulation'] == '202.JSN'
    assert X.export(spec) == doc


def test_exchange_card_recipes_are_editor_valid():
    doc = json.loads((CARDS / 'exchange.json').read_text())
    for name, obj in doc['recipes'].items():
        r = E.Recipe.from_json(obj)
        r.validate()
        assert json.loads(r.dumps()) == obj, name


def test_m34_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m33-prov/fujimod_tracker_m33.json').read_text())
    b = json.loads((DEV / 'reports/m34-prov/fujimod_tracker_m34.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    assert b['counts_m34']['current_feature_status'] == {'NOT_IMPLEMENTED': 52, 'EMULATOR_ONLY': 4} and b['m34_status_changes'] == 0
