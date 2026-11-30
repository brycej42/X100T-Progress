# SPDX-License-Identifier: GPL-2.0-or-later
"""Host-only named recipe library (M39), schema `x100t-recipe-library-1`. This project's own format: it follows the
documented FujiMod concept (up to 255 named recipes, seven favorites on C1-C7, browsing by name, film simulation and
author, hidden recipes), but FujiMod documents no file format, so this is not a claim of FujiMod compatibility.

    {"schema": "x100t-recipe-library-1",
     "recipes": {"NAME.JSN": {recipe object, recipe_editor version 1}, ...},   # at most 255, sorted by entry name
     "favorites": {"c1": "NAME.JSN", ...},                                     # at most seven, each names a recipe
     "hidden": ["NAME.JSN", ...],                                              # sorted, distinct, each names a recipe
     "card_films": {"200.JSN": {film object}, ...},                            # carried as in the exchange format
     "card": {"films_hidden": [IDs], "other_settings": {...}}}                 # carried for exact exchange round trips

Recipe objects are validated with recipe_editor.Recipe.from_json and kept exactly as given, so a library made from an
`x100t-card-exchange-1` document converts back to the identical document (card_exchange.py is not changed). Export is
deterministic: sorted keys, one-space indent, trailing newline. Host only; no camera, no firmware."""
import json
import re

from . import card_exchange as X
from .recipe_editor import Recipe, RecipeError, card_film_id

SCHEMA = 'x100t-recipe-library-1'
MAX_RECIPES = 255
FAVORITES = 7
KINDS = ('color', 'monochrome', 'custom-film')
CARD_FILM_NAME = re.compile(r'^2(0\d|1[0-5])')
TOP_KEYS = {'schema', 'recipes', 'favorites', 'hidden', 'card_films', 'card'}


class LibraryError(ValueError):
    pass


def _monochrome(film):
    return film.startswith(('Monochrome', 'Acros')) or film == 'Sepia'


class Library:
    def __init__(self):
        self._recipes = {}          # entry name -> recipe object (dict, as given)
        self._favorites = {}        # slot 1..7 -> entry name
        self._hidden = set()
        self._card_films = {}
        self._films_hidden = []
        self._other_settings = {}

    # ---------------- entries ----------------
    def __len__(self):
        return len(self._recipes)

    def names(self):
        return sorted(self._recipes)

    def recipe(self, name):
        return Recipe.from_json(self._recipes[name])

    def add(self, name, recipe):
        obj = recipe.to_json() if isinstance(recipe, Recipe) else recipe
        self._add_object(name, obj)

    def _add_object(self, name, obj):
        if not isinstance(name, str) or not X.NAME.match(name):
            raise LibraryError('entry name %r must be 1-43 card-safe characters plus .JSN' % (name,))
        if name in self._recipes:
            raise LibraryError('%s is already in the library' % name)
        if len(self._recipes) >= MAX_RECIPES:
            raise LibraryError('the library holds at most %d recipes' % MAX_RECIPES)
        Recipe.from_json(obj)                                  # RecipeError on anything the editor does not model
        self._recipes[name] = obj

    def replace(self, name, recipe):
        """M40: change an existing entry's recipe; its favorites and hidden flag stay."""
        self._known(name)
        obj = recipe.to_json() if isinstance(recipe, Recipe) else recipe
        Recipe.from_json(obj)
        self._recipes[name] = obj

    def card_film_names(self):
        return sorted(self._card_films)

    def card_film(self, name):
        return self._card_films[name]

    def remove(self, name):
        self._known(name)
        slots = [slot for slot, entry in self._favorites.items() if entry == name]
        if slots:
            raise LibraryError('%s is favorite C%s; clear it first' % (name, ','.join(map(str, sorted(slots)))))
        del self._recipes[name]
        self._hidden.discard(name)

    def _known(self, name):
        if name not in self._recipes:
            raise LibraryError('%s is not in the library' % (name,))

    # ---------------- favorites ----------------
    def favorites(self):
        return dict(sorted(self._favorites.items()))

    def set_favorite(self, slot, name):
        if type(slot) is not int or not 1 <= slot <= FAVORITES:
            raise LibraryError('favorites are C1-C%d' % FAVORITES)
        self._known(name)
        self._favorites[slot] = name

    def clear_favorite(self, slot):
        self._favorites.pop(slot, None)

    # ---------------- hidden ----------------
    def hide(self, name):
        self._known(name)
        self._hidden.add(name)

    def unhide(self, name):
        self._known(name)
        self._hidden.discard(name)

    # ---------------- browsing ----------------
    def browse(self, name=None, film=None, author=None, kind=None, hidden=False):
        """Entry names, sorted. hidden=True lists only hidden recipes; otherwise hidden ones are left out. kind 'color'
        includes recipes on a card film (every card film known so far has a colour base); 'custom-film' lists only those."""
        if kind is not None and kind not in KINDS:
            raise LibraryError('kind must be one of %s' % (KINDS,))
        out = []
        for entry in sorted(self._recipes):
            obj = self._recipes[entry]
            if (entry in self._hidden) != hidden:
                continue
            if name is not None and name.casefold() not in obj['name'].casefold():
                continue
            if film is not None and obj['film_simulation'] != film:
                continue
            if author is not None and obj.get('author') != author:
                continue
            if kind is not None and self._kind(obj['film_simulation']) != kind and not (
                    kind == 'color' and self._kind(obj['film_simulation']) == 'custom-film'):
                continue
            out.append(entry)
        return out

    @staticmethod
    def _kind(film):
        if card_film_id(film) is not None:
            return 'custom-film'
        return 'monochrome' if _monochrome(film) else 'color'

    def authors(self):
        return sorted({obj['author'] for obj in self._recipes.values() if obj.get('author')})

    def films(self):
        return sorted({obj['film_simulation'] for obj in self._recipes.values()})

    # ---------------- card films ----------------
    def add_card_film(self, name, obj):
        if not X.NAME.match(name) or not CARD_FILM_NAME.match(name) or not isinstance(obj, dict):
            raise LibraryError('card film %r must be numbered 200-215' % (name,))
        self._card_films[name] = obj

    def missing_card_films(self):
        have = {card_film_id(name) for name in self._card_films}
        return {entry: obj['film_simulation'] for entry, obj in sorted(self._recipes.items())
                if card_film_id(obj['film_simulation']) is not None and card_film_id(obj['film_simulation']) not in have}

    def validate(self, strict=False):
        missing = self.missing_card_films()
        if strict and missing:
            raise LibraryError('recipes use card films the library does not carry: %s' % missing)
        return missing

    # ---------------- export and import ----------------
    def to_doc(self):
        return {'schema': SCHEMA,
                'recipes': {name: self._recipes[name] for name in sorted(self._recipes)},
                'favorites': {'c%d' % slot: name for slot, name in sorted(self._favorites.items())},
                'hidden': sorted(self._hidden),
                'card_films': {name: self._card_films[name] for name in sorted(self._card_films)},
                'card': {'films_hidden': list(self._films_hidden), 'other_settings': self._other_settings}}

    def dumps(self):
        return json.dumps(self.to_doc(), indent=1, sort_keys=True) + '\n'

    @classmethod
    def from_doc(cls, doc):
        if not isinstance(doc, dict) or doc.get('schema') != SCHEMA:
            raise LibraryError('not an %s document' % SCHEMA)
        unknown = sorted(set(doc) - TOP_KEYS)
        if unknown:
            raise LibraryError('unknown keys %s' % unknown)
        lib = cls()
        for name, obj in doc.get('recipes', {}).items():
            lib._add_object(name, obj)
        for slot, name in doc.get('favorites', {}).items():
            if not X.SLOT.match(slot):
                raise LibraryError('bad favorite slot %r' % (slot,))
            lib.set_favorite(int(slot[1:]), name)
        hidden = doc.get('hidden', [])
        if not isinstance(hidden, list) or len(set(hidden)) != len(hidden):
            raise LibraryError('hidden must list distinct entry names')
        for name in hidden:
            lib.hide(name)
        for name, obj in doc.get('card_films', {}).items():
            lib.add_card_film(name, obj)
        card = doc.get('card', {})
        lib._films_hidden = list(card.get('films_hidden', []))
        lib._other_settings = dict(card.get('other_settings', {}))
        return lib

    @classmethod
    def loads(cls, text):
        try:
            doc = json.loads(text)
        except json.JSONDecodeError as error:
            raise LibraryError('not JSON: %s' % error) from None
        return cls.from_doc(doc)

    # ---------------- the existing exchange format ----------------
    @classmethod
    def from_exchange(cls, doc):
        X.validate(doc)
        lib = cls()
        for name, obj in doc['recipes'].items():
            lib._add_object(name, obj)
        for slot, name in doc['slots'].items():
            lib.set_favorite(int(slot[1:]), name)
        for name, obj in doc['card_films'].items():
            lib.add_card_film(name, obj)
        lib._films_hidden = list(doc['films']['hidden'])
        lib._other_settings = dict(doc.get('other_settings', {}))
        return lib

    def to_exchange(self):
        doc = dict(schema=X.SCHEMA, films=dict(hidden=list(self._films_hidden)),
                   slots={'c%d' % slot: name for slot, name in sorted(self._favorites.items())},
                   recipes=dict(self._recipes), card_films=dict(self._card_films),
                   other_settings=dict(self._other_settings))
        return X.validate(doc)


__all__ = ['Library', 'LibraryError', 'RecipeError', 'SCHEMA', 'MAX_RECIPES', 'FAVORITES']
