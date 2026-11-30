# SPDX-License-Identifier: GPL-2.0-or-later
"""FujiMod HIDE FILMS page, host-only (M30): the page model a user would see, editing the card's SETTINGS.JSN.

Lists every built-in film the X100T emulator mod can show (IDs 0-23 = native film values, names from the recipe
editor's table) and every card film actually on the card (FUJIMOD/FILMS/NNN*.JSN, IDs 200-215 by Jake's NNN rule),
each with SHOW or HIDE. Saving writes {"films": {"hidden": [...]}} into SETTINGS.JSN and keeps every other section
(recipes). The emulated mod reads that file (mod/x100t_fx_recipes.c). FujiMod's rules kept here: the last shown row
cannot be hidden; there is no default hidden set in this study. Nothing on the camera or in firmware changes; this is a
host tool over the card's files. Writes only inside the card root, atomically."""
import json
import os
import re
from pathlib import Path

from .recipe_editor import FILMS

CARD_FILM = re.compile(r'^(2[0-1][0-9])[^/]*\.JSN$', re.IGNORECASE)
BUILTIN_IDS = range(0, 24)


class PageError(ValueError):
    pass


def builtin_rows():
    """(id, label) for each built-in film value, first name in the editor's table order."""
    names = {}
    for name, (value, _native) in FILMS.items():
        names.setdefault(value, name)
    return [(v, names[v]) for v in sorted(names) if v in BUILTIN_IDS]


class HideFilmsPage:
    def __init__(self, card_root):
        self.root = Path(card_root)
        self.settings = self.root / 'FUJIMOD' / 'SETTINGS.JSN'
        self.films = self.root / 'FUJIMOD' / 'FILMS'
        data = self._read()
        hidden = data.get('films', {}).get('hidden', []) if isinstance(data.get('films'), dict) else []
        self.hidden = {h for h in hidden if isinstance(h, int) and not isinstance(h, bool)}

    def _read(self):
        if not self.settings.exists():
            return {}
        try:
            data = json.loads(self.settings.read_text())
        except ValueError as error:
            raise PageError('SETTINGS.JSN is not valid JSON: %s' % error)
        if not isinstance(data, dict):
            raise PageError('SETTINGS.JSN must hold an object')
        return data

    def card_rows(self):
        rows = {}
        if self.films.is_dir():
            for f in sorted(self.films.iterdir()):
                m = CARD_FILM.match(f.name)
                if m and 200 <= int(m.group(1)) <= 215:
                    rows.setdefault(int(m.group(1)), f.name)
        return sorted(rows.items())

    def rows(self):
        """[(id, label, hidden)] in page order: built-in films, then card films."""
        out = [(i, label, i in self.hidden) for i, label in builtin_rows()]
        out += [(i, 'CARD %d (%s)' % (i, name), i in self.hidden) for i, name in self.card_rows()]
        return out

    def ids(self):
        return [i for i, _, _ in self.rows()]

    def set_hidden(self, film_id, hide):
        # M31: 13.0 == 13 and True == 1 in Python, so membership alone accepted floats and bools (a float was then saved
        # and silently dropped on the next read). Only exact ints are film IDs.
        if not isinstance(film_id, int) or isinstance(film_id, bool) or film_id not in self.ids():
            raise PageError('film %r is not on this page' % (film_id,))
        new = set(self.hidden)
        (new.add if hide else new.discard)(film_id)
        if set(self.ids()) <= new:
            raise PageError('the last shown film cannot be hidden')
        self.hidden = new

    def toggle(self, film_id):
        self.set_hidden(film_id, film_id not in self.hidden)

    def save(self):
        """Write films.hidden (only IDs on this page) and keep every other SETTINGS.JSN section."""
        data = self._read()
        films = data.get('films') if isinstance(data.get('films'), dict) else {}
        films = dict(films)
        films['hidden'] = sorted(i for i in self.hidden if i in self.ids())
        data['films'] = films
        self.settings.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.settings.with_suffix('.TMP')
        tmp.write_text(json.dumps(data, indent=1) + '\n')
        os.replace(tmp, self.settings)
        return self.settings

    def card_spec(self):
        """Every file under FUJIMOD/ as {card path: text}: the emulator harness's --recipe-card format."""
        return {p.relative_to(self.root).as_posix(): p.read_text() for p in sorted((self.root / 'FUJIMOD').rglob('*')) if p.is_file()}
