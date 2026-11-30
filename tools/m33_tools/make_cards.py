# SPDX-License-Identifier: GPL-2.0-or-later
"""M33: build the hide-films test cards with the host tools: recipes through recipe_editor.CardLayout (built-in films),
the card-film recipe as card text (the editor's Recipe accepts built-in film names only), card films 200-202 from the M30
page card, and films.hidden through hide_films_page.HideFilmsPage. Writes reports/m33-prov/cards/<name>.json in the
--recipe-card format. Refuses to overwrite. Offline. No camera.

  hide3      hidden [0, 5, 202]: Provia (first in stock's picker order), Sepia (last), card film 202
             C1 Sepia (5), C2 Provia (0), C3 202.JSN, C4 Velvia (3, visible)
  unhidden   the same files, hidden []
  allhidden  SETTINGS.JSN written directly with every built-in and card ID hidden (the page refuses that; the mod must
             keep rows anyway), C1 Sepia"""
import json
import sys
import tempfile
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev.hide_films_page import HideFilmsPage  # noqa: E402
from x100t_dev.recipe_editor import CardLayout, Recipe  # noqa: E402

OUT = DEV / 'reports/m33-prov/cards'
SOURCE = DEV / 'reports/m30-prov/page/hidden.json'
CARD_RECIPE = '{"v": 1, "name": "CARD202", "film_simulation": "202.JSN"}\n'


def base(root):
    src = json.loads(SOURCE.read_text())
    for name in ('200.JSN', '201.JSN', '202.JSN'):
        f = root / 'FUJIMOD/FILMS' / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(src['FUJIMOD/FILMS/' + name])
    layout = CardLayout(root)
    layout.save(1, 'SEPIA.JSN', Recipe(name='SEPIA', film_simulation='Sepia'))
    layout.save(2, 'PROVIA.JSN', Recipe(name='PROVIA', film_simulation='Provia'))
    layout.save(4, 'VELVIA.JSN', Recipe(name='VELVIA', film_simulation='Velvia'))
    (root / 'FUJIMOD/RECIPES/CARD202.JSN').write_text(CARD_RECIPE)
    s = root / 'FUJIMOD/SETTINGS.JSN'
    data = json.loads(s.read_text())
    data['recipes']['c3'] = 'CARD202.JSN'
    s.write_text(json.dumps(data, indent=1) + '\n')


def build(name, hidden, direct=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        base(root)
        page = HideFilmsPage(root)
        if direct:
            s = root / 'FUJIMOD/SETTINGS.JSN'
            data = json.loads(s.read_text())
            data['films'] = {'hidden': hidden}
            s.write_text(json.dumps(data, indent=1) + '\n')
        else:
            for i in hidden:
                page.set_hidden(i, True)
            page.save()
        spec = HideFilmsPage(root).card_spec()
    out = OUT / (name + '.json')
    if out.exists():
        raise SystemExit('refusing to overwrite %s' % out)
    out.write_text(json.dumps(spec, indent=1))
    return spec


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    build('hide3', [0, 5, 202])
    build('unhidden', [])
    build('allhidden', list(range(0, 24)) + [200, 201, 202], direct=True)
    for f in sorted(OUT.glob('*.json')):
        spec = json.loads(f.read_text())
        print(f.name, json.loads(spec['FUJIMOD/SETTINGS.JSN']), sorted(spec))


if __name__ == '__main__':
    main()
