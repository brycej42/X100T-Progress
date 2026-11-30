# SPDX-License-Identifier: GPL-2.0-or-later
"""Host-only recipe browser and editor (M40) over the recipe library (recipe_library.py, x100t-recipe-library-1).
Deterministic text output; every change is validated by the recipe model and written atomically (a temporary file in
the same directory, then os.replace). Nothing here talks to a camera or the emulator mod, and nothing claims FujiMod
file-format compatibility.

    python -m x100t_dev.recipe_browser LIBRARY.json COMMAND ...

    init                                         create an empty library (refuses an existing file)
    list [--name TEXT] [--film F] [--author A] [--kind color|monochrome|custom-film] [--hidden]
    show ENTRY                                   every setting of one recipe, as JSON
    new ENTRY --name NAME --film FILM [--author A] [--description D] [--set KEY=VALUE ...]
    edit ENTRY --set KEY=VALUE [...]              change settings (value: integer, null, or text)
    duplicate ENTRY NEW_ENTRY [--name NAME]
    delete ENTRY --yes                           without --yes nothing is deleted
    pin ENTRY C1..C7 | unpin C1..C7 | favorites
    hide ENTRY | unhide ENTRY
    missing                                      recipes whose card film the library does not carry (exit 1 if any)
    add-card-film FILE                           carry a card film object (file named 200-215*.JSN)
    import FILE [--favorites]                    merge a library or x100t-card-exchange-1 document
    export FILE | export-exchange FILE

Exit status: 0 done, 1 missing card films reported, 2 refused (nothing written)."""
import argparse
import json
import os
import sys
from pathlib import Path

from . import card_exchange as X
from .recipe_editor import Recipe, RecipeError
from .recipe_library import KINDS, Library, LibraryError


class Refused(Exception):
    pass


def load(path):
    if not path.exists():
        raise Refused('%s does not exist; run init first' % path)
    return Library.loads(path.read_text(encoding='utf-8'))


def save(path, library):
    text = library.dumps()
    temporary = path.with_name(path.name + '.tmp-%d' % os.getpid())
    try:
        temporary.write_text(text, encoding='utf-8', newline='\n')
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def write_document(path, text):
    path = Path(path)
    temporary = path.with_name(path.name + '.tmp-%d' % os.getpid())
    try:
        temporary.write_text(text, encoding='utf-8', newline='\n')
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def value_of(text):
    if text == 'null':
        return None
    try:
        return int(text)
    except ValueError:
        return text


def settings(pairs):
    out = {}
    for pair in pairs or []:
        if '=' not in pair:
            raise Refused('--set needs KEY=VALUE, got %r' % pair)
        key, text = pair.split('=', 1)
        out[key] = value_of(text)
    return out


def merged(obj, changes):
    new = dict(obj)
    for key, value in changes.items():
        if value is None:
            new.pop(key, None)
        else:
            new[key] = value
    return Recipe.from_json(new).to_json()


def slot_of(text):
    if not X.SLOT.match(text.lower()):
        raise Refused('favorite slots are C1-C7, got %r' % text)
    return int(text[1:])


def line(library, entry, slots):
    obj = library.recipe(entry).to_json()
    parts = [entry, '"%s"' % obj['name'], obj['film_simulation']]
    if obj.get('author'):
        parts.append('by %s' % obj['author'])
    parts += ['C%d' % s for s, e in sorted(slots.items()) if e == entry]
    if entry in library.browse(hidden=True):
        parts.append('HIDDEN')
    missing = library.missing_card_films().get(entry)
    if missing:
        parts.append('MISSING CARD FILM %s' % missing)
    return '  '.join(parts)


def merge(library, doc, favorites, out):
    other = Library.from_exchange(doc) if doc.get('schema') == X.SCHEMA else Library.from_doc(doc)
    conflicts, added, skipped = [], 0, 0
    for name in other.names():
        theirs = other.recipe(name).to_json()
        if name in library.names():
            if library.recipe(name).to_json() == theirs:
                skipped += 1
            else:
                conflicts.append(name)
        added += name not in library.names()
    for name in other.card_film_names():
        if name in library.card_film_names() and library.card_film(name) != other.card_film(name):
            conflicts.append(name)
    if conflicts:
        raise Refused('conflicting entries (nothing imported): %s' % ', '.join(sorted(conflicts)))
    for name in other.names():
        if name not in library.names():
            library.add(name, other._recipes[name])
    for name in other.card_film_names():
        if name not in library.card_film_names():
            library.add_card_film(name, other.card_film(name))
    for name in other.browse(hidden=True):
        library.hide(name)
    if favorites:
        for slot, name in other.favorites().items():
            library.set_favorite(slot, name)
        if not library._films_hidden and not library._other_settings:
            library._films_hidden, library._other_settings = list(other._films_hidden), dict(other._other_settings)
    print('imported %d, skipped %d identical' % (added, skipped), file=out)


def parser():
    p = argparse.ArgumentParser(prog='x100t_dev.recipe_browser')
    p.add_argument('library', type=Path)
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('init')
    ls = sub.add_parser('list')
    for flag in ('--name', '--film', '--author', '--kind'):
        ls.add_argument(flag)
    ls.add_argument('--hidden', action='store_true')
    sub.add_parser('show').add_argument('entry')
    new = sub.add_parser('new')
    new.add_argument('entry')
    new.add_argument('--name', required=True)
    new.add_argument('--film', required=True)
    new.add_argument('--author')
    new.add_argument('--description')
    new.add_argument('--set', action='append')
    edit = sub.add_parser('edit')
    edit.add_argument('entry')
    edit.add_argument('--set', action='append', required=True)
    dup = sub.add_parser('duplicate')
    dup.add_argument('entry')
    dup.add_argument('new_entry')
    dup.add_argument('--name')
    delete = sub.add_parser('delete')
    delete.add_argument('entry')
    delete.add_argument('--yes', action='store_true')
    pin = sub.add_parser('pin')
    pin.add_argument('entry')
    pin.add_argument('slot')
    sub.add_parser('unpin').add_argument('slot')
    sub.add_parser('favorites')
    sub.add_parser('hide').add_argument('entry')
    sub.add_parser('unhide').add_argument('entry')
    sub.add_parser('missing')
    sub.add_parser('add-card-film').add_argument('file', type=Path)
    imp = sub.add_parser('import')
    imp.add_argument('file', type=Path)
    imp.add_argument('--favorites', action='store_true')
    sub.add_parser('export').add_argument('file', type=Path)
    sub.add_parser('export-exchange').add_argument('file', type=Path)
    return p


def run(args, out):
    path = args.library
    if args.command == 'init':
        if path.exists():
            raise Refused('%s exists; not overwritten' % path)
        save(path, Library())
        return 0
    library = load(path)
    slots = library.favorites()
    if args.command == 'list':
        if args.kind is not None and args.kind not in KINDS:
            raise Refused('--kind must be one of %s' % ', '.join(KINDS))
        for entry in library.browse(name=args.name, film=args.film, author=args.author, kind=args.kind, hidden=args.hidden):
            print(line(library, entry, slots), file=out)
        return 0
    if args.command == 'show':
        if args.entry not in library.names():
            raise Refused('%s is not in the library' % args.entry)
        print(json.dumps(library.recipe(args.entry).to_json(), indent=1), file=out)
        return 0
    if args.command == 'favorites':
        for slot, entry in slots.items():
            print('C%d %s' % (slot, entry), file=out)
        return 0
    if args.command == 'missing':
        missing = library.missing_card_films()
        for entry, film in missing.items():
            print('%s %s' % (entry, film), file=out)
        return 1 if missing else 0
    if args.command == 'export':
        write_document(args.file, library.dumps())
        return 0
    if args.command == 'export-exchange':
        write_document(args.file, json.dumps(library.to_exchange(), indent=1) + '\n')
        return 0
    if args.command == 'new':
        obj = dict(v=1, name=args.name, film_simulation=args.film)
        for key in ('author', 'description'):
            if getattr(args, key) is not None:
                obj[key] = getattr(args, key)
        library.add(args.entry, merged(Recipe(name=args.name).to_json() | obj, settings(args.set)))
    elif args.command == 'edit':
        if args.entry not in library.names():
            raise Refused('%s is not in the library' % args.entry)
        library.replace(args.entry, merged(library.recipe(args.entry).to_json(), settings(args.set)))
    elif args.command == 'duplicate':
        if args.entry not in library.names():
            raise Refused('%s is not in the library' % args.entry)
        obj = library.recipe(args.entry).to_json()
        if args.name:
            obj['name'] = args.name
        library.add(args.new_entry, Recipe.from_json(obj).to_json())
    elif args.command == 'delete':
        if not args.yes:
            print('would delete %s; repeat with --yes to delete' % args.entry, file=out)
            return 2
        library.remove(args.entry)
    elif args.command == 'pin':
        library.set_favorite(slot_of(args.slot), args.entry)
    elif args.command == 'unpin':
        library.clear_favorite(slot_of(args.slot))
    elif args.command == 'hide':
        library.hide(args.entry)
    elif args.command == 'unhide':
        library.unhide(args.entry)
    elif args.command == 'add-card-film':
        library.add_card_film(args.file.name, json.loads(args.file.read_text(encoding='utf-8')))
    elif args.command == 'import':
        merge(library, json.loads(args.file.read_text(encoding='utf-8')), args.favorites, out)
    save(path, library)
    return 0


def main(argv=None, stdout=None):
    out = stdout or sys.stdout
    try:
        args = parser().parse_args(argv)
    except SystemExit as error:
        return 2 if error.code else 0
    try:
        return run(args, out)
    except (Refused, LibraryError, RecipeError, KeyError, json.JSONDecodeError) as error:
        print('refused: %s' % error, file=out)
        return 2


if __name__ == '__main__':
    sys.exit(main())
