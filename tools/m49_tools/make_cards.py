# SPDX-License-Identifier: GPL-2.0-or-later
"""M49: test cards for the native recipe library, in the --recipe-card format ({card path: text}).

The valid recipes are made with the host library (recipe_library.Library), exported as an x100t-card-exchange-1
document and turned into card files by card_exchange.to_card_spec, so the card is exactly what the host tools write.
Files the host tools refuse to write are added directly, as a damaged card would hold them. Card films 200-202 are
the M30 page card's. Writes reports/m49-prov/cards/<name>.json; refuses to overwrite. Offline; no camera.

  library  eight loadable recipes (stock, added, card and hidden films; every effect; a long name; two recipes with
           one name), favorites C2 and C5, films.hidden [3] (Velvia), and seven files the body must leave out:
           malformed, truncated, unsupported version, a missing card film, keys this body does not apply, a non-8.3
           name and a non-recipe extension; one name with non-ASCII letters
  empty    card films and SETTINGS.JSN, no RECIPES folder
  many     40 small valid recipes R00.JSN-R39.JSN: the first 32 by name are listed
Usage: python reports/m49_tools/make_cards.py"""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange  # noqa: E402
from x100t_dev.recipe_editor import Recipe  # noqa: E402
from x100t_dev.recipe_library import Library  # noqa: E402

OUT = DEV / 'reports/m49-prov/cards'
FILMS = DEV / 'reports/m30-prov/page/hidden.json'
LONG_NAME = 'An Unusually Long Recipe Name For Browsing'          # 41 characters: the row shows the first 27 (23 + C)

VALID = {
    'A_PROV.JSN': dict(name='Bright Provia', film_simulation='Provia', grain_roughness='Weak', grain_size='Small', clarity=2),
    'B_CC.JSN': dict(name='Classic Chrome Street', film_simulation='Classic Chrome', color_chrome_effect='Strong',
                     color_chrome_fx_blue='Weak', halation_strength='Medium', halation_color='Warm'),
    'C_ACROS.JSN': dict(name='Acros Grain', film_simulation='Acros', grain_roughness='Strong', grain_size='Large'),
    'D_CARD.JSN': dict(name='Card Film 200', film_simulation='200.JSN'),
    'E_VELV.JSN': dict(name='Hidden Velvia', film_simulation='Velvia'),
    'F_LONG.JSN': dict(name=LONG_NAME, film_simulation='Astia'),
    'G_DUP1.JSN': dict(name='Duplicate', film_simulation='Pro Neg. Hi'),
    'G_DUP2.JSN': dict(name='Duplicate', film_simulation='Pro Neg. Std'),
    'H_ALL.JSN': dict(name='Every Effect', film_simulation='Eterna', grain_roughness='Strong', grain_size='Large',
                      halation_strength='Ultra', halation_color='Neutral', halation_size='Large',
                      color_chrome_effect='Strong', color_chrome_fx_blue='Strong', clarity=-2),
}
FAVORITES = {'c2': 'B_CC.JSN', 'c5': 'H_ALL.JSN'}
# Written as a damaged or foreign card would hold them; none may be listed.
BAD = {
    'X_BAD.JSN': '{"v": 1, "name": "Malformed", "film_simulation": }\n',
    'X_TRUNC.JSN': '{"v": 1, "name": "Truncated", "film_simulation": "Provia", "grain_ro',
    'X_VER.JSN': '{"v": 2, "name": "Future", "film_simulation": "Provia"}\n',
    'X_MISS.JSN': '{"v": 1, "name": "Missing Card Film", "film_simulation": "205.JSN"}\n',
    'X_PART.JSN': '{"v": 1, "name": "Exposure", "film_simulation": "Provia", "exposure_compensation_thirds": 3}\n',
    'TOOLONGNAME.JSN': '{"v": 1, "name": "Not 8.3", "film_simulation": "Provia"}\n',
    'NOTES.TXT': 'not a recipe\n',
}
UTF8 = {'U_CAFE.JSN': '{"v": 1, "name": "Café Noir", "film_simulation": "Classic Negative"}\n'}


def card_films():
    src = json.loads(FILMS.read_text())
    return {name: json.loads(src['FUJIMOD/FILMS/' + name]) for name in ('200.JSN', '201.JSN', '202.JSN')}


def library_card(recipes, favorites, hidden):
    library = Library()
    for name, obj in card_films().items():
        library.add_card_film(name, obj)
    for name, fields in recipes.items():
        library.add(name, Recipe.from_json(dict(v=1, **fields)))
    for slot, name in favorites.items():
        library.set_favorite(int(slot[1:]), name)
    doc = library.to_exchange()
    doc['films']['hidden'] = hidden
    card_exchange.validate(doc)
    return card_exchange.to_card_spec(doc)


def write(name, spec):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f'{name}.json'
    if path.exists():
        raise SystemExit('refusing to overwrite ' + str(path))
    path.write_text(json.dumps(spec, indent=1, sort_keys=True) + '\n')
    print(name, len(spec), 'files')


def main():
    spec = library_card(VALID, FAVORITES, [3])
    for name, text in {**BAD, **UTF8}.items():
        spec['FUJIMOD/RECIPES/' + name] = text
    write('library', spec)
    empty = {path: text for path, text in library_card({}, {}, []).items()}
    write('empty', empty)
    write('many', library_card({f'R{i:02d}.JSN': dict(name=f'Recipe {i:02d}', film_simulation='Provia') for i in range(40)}, {}, []))


if __name__ == '__main__':
    main()
