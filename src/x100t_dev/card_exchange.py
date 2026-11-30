# SPDX-License-Identifier: GPL-2.0-or-later
"""Card exchange format (M33 prototype): one JSON document carrying everything the X100T emulator mod reads from
FUJIMOD/ on the card, so another emulator or tool could import it without our directory layout.

    {"schema": "x100t-card-exchange-1",
     "films": {"hidden": [IDs]},                          # built-in 0-23, card 200-215, as in SETTINGS.JSN
     "slots": {"c1": "SEPIA.JSN", ...},                   # SETTINGS.JSN "recipes" assignments
     "recipes": {"SEPIA.JSN": {recipe object}, ...},      # RECIPES/*.JSN, objects as written
     "card_films": {"200.JSN": {film object}, ...},       # FILMS/*.JSN
     "other_settings": {...}}                             # any other SETTINGS.JSN sections, kept verbatim

`export(card_spec)` reads the --recipe-card form ({card path: text}); `to_card_spec(doc)` writes it back. Import
validates IDs (exact ints in 0-23 or 200-215), slot names c1..c7, file names, and that every slot names a recipe in the
document. Recipe and film objects are carried, not reinterpreted. Host only; no camera, no firmware."""
import json
import re

SCHEMA = 'x100t-card-exchange-1'
SLOT = re.compile(r'^c[1-7]$')
NAME = re.compile(r'^[A-Za-z0-9_.-]{1,43}\.JSN$', re.IGNORECASE)


class ExchangeError(ValueError):
    pass


def _valid_id(i):
    return type(i) is int and (0 <= i <= 23 or 200 <= i <= 215)


def export(card_spec):
    settings = json.loads(card_spec.get('FUJIMOD/SETTINGS.JSN', '{}'))
    doc = dict(schema=SCHEMA, films=dict(hidden=list(settings.get('films', {}).get('hidden', []))),
               slots=dict(settings.get('recipes', {})), recipes={}, card_films={},
               other_settings={k: v for k, v in settings.items() if k not in ('films', 'recipes')})
    for path, text in sorted(card_spec.items()):
        if path.startswith('FUJIMOD/RECIPES/'):
            doc['recipes'][path.rsplit('/', 1)[1]] = json.loads(text)
        elif path.startswith('FUJIMOD/FILMS/'):
            doc['card_films'][path.rsplit('/', 1)[1]] = json.loads(text)
    validate(doc)
    return doc


def validate(doc):
    if not isinstance(doc, dict) or doc.get('schema') != SCHEMA:
        raise ExchangeError('not an %s document' % SCHEMA)
    hidden = doc.get('films', {}).get('hidden')
    if not isinstance(hidden, list) or not all(_valid_id(i) for i in hidden) or len(set(hidden)) != len(hidden):
        raise ExchangeError('films.hidden must list distinct film IDs (ints 0-23 or 200-215)')
    for slot, name in doc.get('slots', {}).items():
        if not SLOT.match(slot) or not isinstance(name, str) or not NAME.match(name):
            raise ExchangeError('bad slot %r -> %r' % (slot, name))
        if name not in doc.get('recipes', {}):
            raise ExchangeError('slot %s names %s, which the document does not carry' % (slot, name))
    for group in ('recipes', 'card_films'):
        for name, obj in doc.get(group, {}).items():
            if not NAME.match(name) or not isinstance(obj, dict):
                raise ExchangeError('bad %s entry %r' % (group, name))
    for name in doc.get('card_films', {}):
        if not re.match(r'^2(0\d|1[0-5])', name):
            raise ExchangeError('card film %s is not numbered 200-215' % name)
    return doc


def to_card_spec(doc):
    validate(doc)
    settings = dict(doc.get('other_settings', {}))
    settings['recipes'] = dict(doc['slots'])
    settings['films'] = dict(hidden=list(doc['films']['hidden']))
    spec = {'FUJIMOD/SETTINGS.JSN': json.dumps(settings, indent=1) + '\n'}
    for name, obj in doc['recipes'].items():
        spec['FUJIMOD/RECIPES/' + name] = json.dumps(obj, indent=1) + '\n'
    for name, obj in doc['card_films'].items():
        spec['FUJIMOD/FILMS/' + name] = json.dumps(obj, indent=1) + '\n'
    return spec
