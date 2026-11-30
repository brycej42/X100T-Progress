# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 Gate 2: a card built only with the host tools, carried through the exchange format and back.

recipe_editor.CardLayout writes every recipe, including the card-film recipes it now accepts (C3 = 202.JSN, hidden;
C5 = 201.JSN, visible); card films 200-202 come from the M30 page card; HideFilmsPage hides 0, 5 and 202. The card is
exported with card_exchange.export, written as reports/m34-prov/cards/exchange.json, read back, converted with
to_card_spec and written as reports/m34-prov/cards/from-exchange.json (the --recipe-card the emulator runs boot).
Refuses to overwrite. Offline. No camera."""
import json
import sys
import tempfile
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange as X  # noqa: E402
from x100t_dev.hide_films_page import HideFilmsPage  # noqa: E402
from x100t_dev.recipe_editor import CardLayout, Recipe  # noqa: E402

OUT = DEV / 'reports/m34-prov/cards'
SOURCE = DEV / 'reports/m30-prov/page/hidden.json'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    targets = [OUT / 'exchange.json', OUT / 'from-exchange.json']
    if any(t.exists() for t in targets):
        raise SystemExit('refusing to overwrite')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src = json.loads(SOURCE.read_text())
        for name in ('200.JSN', '201.JSN', '202.JSN'):
            f = root / 'FUJIMOD/FILMS' / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(src['FUJIMOD/FILMS/' + name])
        layout = CardLayout(root)
        for slot, file_name, recipe in ((1, 'SEPIA.JSN', Recipe(name='SEPIA', film_simulation='Sepia')),
                                        (2, 'PROVIA.JSN', Recipe(name='PROVIA', film_simulation='Provia')),
                                        (3, 'CARD202.JSN', Recipe(name='CARD202', film_simulation='202.JSN')),
                                        (4, 'VELVIA.JSN', Recipe(name='VELVIA', film_simulation='Velvia')),
                                        (5, 'CARD201.JSN', Recipe(name='CARD201', film_simulation='201.JSN'))):
            layout.save(slot, file_name, recipe)
        page = HideFilmsPage(root)
        for i in (0, 5, 202):
            page.set_hidden(i, True)
        page.save()
        spec = HideFilmsPage(root).card_spec()
    doc = X.export(spec)
    targets[0].write_text(json.dumps(doc, indent=1))
    back = X.to_card_spec(json.loads(targets[0].read_text()))
    targets[1].write_text(json.dumps(back, indent=1))
    print(doc['films'], doc['slots'], sorted(back))


if __name__ == '__main__':
    main()
