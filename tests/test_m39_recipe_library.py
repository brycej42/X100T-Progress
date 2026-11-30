# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 host tier: the host-only named recipe library (src/x100t_dev/recipe_library.py), schema x100t-recipe-library-1.
Up to 255 named recipes (the documented FujiMod limit), seven favorites C1-C7, hidden recipes, browsing and filtering,
validation of missing card films, deterministic export and import, and exact round trips with the existing
x100t-card-exchange-1 format (which this module does not change). Written before the implementation. No camera; this
is not a claim of FujiMod file-format compatibility."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange as X  # noqa: E402
from x100t_dev import recipe_editor as E  # noqa: E402
from x100t_dev import recipe_library as L  # noqa: E402

EXCHANGE = DEV / 'reports/m34-prov/cards/exchange.json'


def recipe(name, film='Provia', author=None, **kw):
    return E.Recipe(name=name, film_simulation=film, author=author, **kw)


def small():
    lib = L.Library()
    lib.add('SEPIA.JSN', recipe('Sepia days', 'Sepia', author='Ann'))
    lib.add('VELVIA.JSN', recipe('Bright', 'Velvia', author='Bo'))
    lib.add('MONO.JSN', recipe('Mono yellow', 'Monochrome Yellow', author='Ann'))
    lib.add('CARD.JSN', recipe('Card', '202.JSN'))
    lib.add_card_film('202.JSN', {'name': 'Base pro-neg-std', 'base': 'pro-neg-std'})
    return lib


# ---------------- limits and names ----------------
def test_limits_match_the_documented_concept():
    assert L.MAX_RECIPES == 255 and L.FAVORITES == 7 and L.SCHEMA == 'x100t-recipe-library-1'


def test_255_recipes_fit_and_the_256th_is_refused():
    lib = L.Library()
    for i in range(255):
        lib.add('R%03d.JSN' % i, recipe('Recipe %d' % i))
    with pytest.raises(L.LibraryError):
        lib.add('R255.JSN', recipe('one too many'))
    assert len(lib) == 255


@pytest.mark.parametrize('bad', ['', 'NO_EXTENSION', 'A' * 44 + '.JSN', 'SPACE NAME.JSN', '../ESCAPE.JSN'])
def test_entry_names_follow_the_card_file_rule(bad):
    with pytest.raises(L.LibraryError):
        L.Library().add(bad, recipe('x'))


def test_duplicate_names_are_refused_and_recipes_are_validated():
    lib = small()
    with pytest.raises(L.LibraryError):
        lib.add('SEPIA.JSN', recipe('again'))
    with pytest.raises(E.RecipeError):
        lib.add('BAD.JSN', E.Recipe(name='bad', highlight=3))


# ---------------- favorites ----------------
def test_seven_favorites_name_existing_recipes():
    lib = small()
    lib.set_favorite(1, 'SEPIA.JSN')
    lib.set_favorite(7, 'CARD.JSN')
    assert lib.favorites() == {1: 'SEPIA.JSN', 7: 'CARD.JSN'}
    for slot in (0, 8):
        with pytest.raises(L.LibraryError):
            lib.set_favorite(slot, 'SEPIA.JSN')
    with pytest.raises(L.LibraryError):
        lib.set_favorite(2, 'MISSING.JSN')
    lib.clear_favorite(1)
    assert lib.favorites() == {7: 'CARD.JSN'}


def test_removing_a_favorite_recipe_is_refused():
    lib = small()
    lib.set_favorite(3, 'MONO.JSN')
    with pytest.raises(L.LibraryError):
        lib.remove('MONO.JSN')
    lib.clear_favorite(3)
    lib.remove('MONO.JSN')
    assert 'MONO.JSN' not in lib.names()


# ---------------- browsing and filtering ----------------
def test_browse_by_name_film_author_and_kind():
    lib = small()
    assert lib.browse() == ['CARD.JSN', 'MONO.JSN', 'SEPIA.JSN', 'VELVIA.JSN']          # sorted by entry (file) name
    assert lib.browse(name='mono') == ['MONO.JSN']                                      # case-insensitive substring
    assert lib.browse(film='Velvia') == ['VELVIA.JSN']
    assert lib.browse(author='Ann') == ['MONO.JSN', 'SEPIA.JSN']
    assert lib.browse(kind='monochrome') == ['MONO.JSN', 'SEPIA.JSN']
    assert lib.browse(kind='color') == ['CARD.JSN', 'VELVIA.JSN']
    assert lib.browse(kind='custom-film') == ['CARD.JSN']
    assert lib.authors() == ['Ann', 'Bo'] and lib.films() == ['202.JSN', 'Monochrome Yellow', 'Sepia', 'Velvia']


def test_hidden_recipes_leave_browsing_but_stay_listed():
    lib = small()
    lib.hide('VELVIA.JSN')
    assert 'VELVIA.JSN' not in lib.browse() and lib.browse(hidden=True) == ['VELVIA.JSN']
    lib.unhide('VELVIA.JSN')
    assert 'VELVIA.JSN' in lib.browse()
    with pytest.raises(L.LibraryError):
        lib.hide('MISSING.JSN')


def test_unknown_filter_is_refused():
    with pytest.raises(L.LibraryError):
        small().browse(kind='sparkly')


# ---------------- card films ----------------
def test_missing_card_films_are_reported_and_refused_strictly():
    lib = small()
    assert lib.missing_card_films() == {}
    lib.add('GONE.JSN', recipe('Gone', '205.JSN'))
    assert lib.missing_card_films() == {'GONE.JSN': '205.JSN'}
    with pytest.raises(L.LibraryError):
        lib.validate(strict=True)
    lib.validate()                                            # non-strict: reported, not refused


# ---------------- export and import ----------------
def test_export_is_deterministic_and_imports_exactly():
    a, b = small(), small()
    a.set_favorite(1, 'SEPIA.JSN')
    b.set_favorite(1, 'SEPIA.JSN')
    a.hide('VELVIA.JSN')
    b.hide('VELVIA.JSN')
    text = a.dumps()
    assert text == b.dumps() and text.endswith('\n')
    again = L.Library.loads(text)
    assert again.dumps() == text
    doc = json.loads(text)
    assert doc['schema'] == L.SCHEMA and list(doc['recipes']) == sorted(doc['recipes'])


@pytest.mark.parametrize('mutate', [
    lambda d: d.update(schema='x100t-recipe-library-2'),
    lambda d: d.update(extra=1),
    lambda d: d['favorites'].update(c8='SEPIA.JSN'),
    lambda d: d['favorites'].update(c2='MISSING.JSN'),
    lambda d: d['hidden'].append('MISSING.JSN'),
    lambda d: d['hidden'].append(d['hidden'][0]),
    lambda d: d['recipes']['SEPIA.JSN'].update(highlight=9),
    lambda d: d['card_films'].update({'216.JSN': {}}),
])
def test_import_refuses_invalid_documents(mutate):
    lib = small()
    lib.set_favorite(1, 'SEPIA.JSN')
    lib.hide('VELVIA.JSN')
    doc = json.loads(lib.dumps())
    mutate(doc)
    with pytest.raises((L.LibraryError, E.RecipeError)):
        L.Library.loads(json.dumps(doc))


# ---------------- the existing exchange format is preserved ----------------
def test_exchange_round_trip_is_exact():
    doc = json.loads(EXCHANGE.read_text())
    lib = L.Library.from_exchange(doc)
    assert lib.to_exchange() == doc
    assert X.to_card_spec(lib.to_exchange()) == X.to_card_spec(doc)


def test_exchange_slots_become_favorites_and_back():
    doc = json.loads(EXCHANGE.read_text())
    lib = L.Library.from_exchange(doc)
    assert {('c%d' % k): v for k, v in lib.favorites().items()} == doc['slots']
    assert sorted(lib.names()) == sorted(doc['recipes'])


def test_library_recipes_are_preserved_through_exchange():
    lib = small()
    lib.set_favorite(1, 'SEPIA.JSN')
    lib.set_favorite(2, 'CARD.JSN')
    back = L.Library.from_exchange(lib.to_exchange())
    assert back.names() == lib.names()
    assert all(back.recipe(n).to_json() == lib.recipe(n).to_json() for n in lib.names())
    assert back.favorites() == lib.favorites()
    X.validate(lib.to_exchange())                              # still a valid exchange-1 document


def test_exchange_module_is_unchanged_by_m39():
    import hashlib
    sealed = {l.split(' *./', 1)[1]: l.split(' *./', 1)[0] for l in (DEV / 'records/m38-end/sources.sha256').read_text().splitlines()}
    path = 'src/x100t_dev/card_exchange.py'
    assert hashlib.sha256((DEV / path).read_bytes()).hexdigest() == sealed[path]
