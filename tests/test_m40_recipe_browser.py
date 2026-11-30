# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 host tier: the recipe browser and editor CLI (src/x100t_dev/recipe_browser.py) over the M39 library
(x100t-recipe-library-1). Written before the implementation. Host only; no camera; no FujiMod format claim."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange as X  # noqa: E402
from x100t_dev import recipe_library as L  # noqa: E402
from x100t_dev import recipe_browser as B  # noqa: E402

EXCHANGE = DEV / 'reports/m34-prov/cards/exchange.json'


def cli(lib, *args):
    """Run the CLI; returns (exit code, stdout)."""
    import io
    out = io.StringIO()
    code = B.main([str(lib), *args], stdout=out)
    return code, out.getvalue()


@pytest.fixture
def lib(tmp_path):
    path = tmp_path / 'library.json'
    assert cli(path, 'init')[0] == 0
    assert cli(path, 'new', 'VELVIA.JSN', '--name', 'Bright day', '--film', 'Velvia', '--author', 'Ann')[0] == 0
    assert cli(path, 'new', 'MONO.JSN', '--name', 'Mono yellow', '--film', 'Monochrome Yellow', '--author', 'Bo')[0] == 0
    assert cli(path, 'new', 'CARD.JSN', '--name', 'Card neg', '--film', '202.JSN')[0] == 0
    return path


def test_init_refuses_to_overwrite(lib):
    code, out = cli(lib, 'init')
    assert code == 2 and 'exists' in out


def test_list_is_sorted_and_marks_missing_card_films(lib):
    code, out = cli(lib, 'list')
    assert code == 0
    lines = out.strip().splitlines()
    assert [l.split()[0] for l in lines] == ['CARD.JSN', 'MONO.JSN', 'VELVIA.JSN']
    assert 'MISSING CARD FILM 202.JSN' in lines[0] and 'MISSING' not in lines[1]


def test_search_and_filters(lib):
    assert cli(lib, 'list', '--name', 'bright')[1].split()[0] == 'VELVIA.JSN'
    assert cli(lib, 'list', '--film', 'Monochrome Yellow')[1].split()[0] == 'MONO.JSN'
    assert cli(lib, 'list', '--author', 'Bo')[1].split()[0] == 'MONO.JSN'
    assert [l.split()[0] for l in cli(lib, 'list', '--kind', 'monochrome')[1].splitlines()] == ['MONO.JSN']
    assert [l.split()[0] for l in cli(lib, 'list', '--kind', 'custom-film')[1].splitlines()] == ['CARD.JSN']
    assert cli(lib, 'list', '--kind', 'sparkly')[0] == 2


def test_show_prints_every_setting(lib):
    code, out = cli(lib, 'show', 'VELVIA.JSN')
    assert code == 0
    shown = json.loads(out)
    assert shown['name'] == 'Bright day' and shown['film_simulation'] == 'Velvia' and shown['author'] == 'Ann'
    assert {'dynamic_range', 'white_balance', 'highlight', 'shadow', 'color', 'sharpness', 'high_iso_nr'} <= set(shown)
    assert cli(lib, 'show', 'NOPE.JSN')[0] == 2


def test_edit_validates_and_keeps_the_rest(lib):
    assert cli(lib, 'edit', 'VELVIA.JSN', '--set', 'highlight=-1', '--set', 'dynamic_range=DR200')[0] == 0
    shown = json.loads(cli(lib, 'show', 'VELVIA.JSN')[1])
    assert shown['highlight'] == -1 and shown['dynamic_range'] == 'DR200' and shown['author'] == 'Ann'
    code, out = cli(lib, 'edit', 'VELVIA.JSN', '--set', 'highlight=7')
    assert code == 2 and 'highlight' in out
    assert json.loads(cli(lib, 'show', 'VELVIA.JSN')[1])['highlight'] == -1          # nothing written on refusal
    assert cli(lib, 'edit', 'VELVIA.JSN', '--set', 'colour=1')[0] == 2               # unknown key


def test_new_refuses_bad_names_and_duplicates(lib):
    assert cli(lib, 'new', 'VELVIA.JSN', '--name', 'x', '--film', 'Provia')[0] == 2
    assert cli(lib, 'new', 'BAD NAME.JSN', '--name', 'x', '--film', 'Provia')[0] == 2
    assert cli(lib, 'new', 'X.JSN', '--name', 'x', '--film', 'Kodachrome')[0] == 2


def test_duplicate_copies_with_a_new_name(lib):
    assert cli(lib, 'duplicate', 'VELVIA.JSN', 'VELVIA2.JSN', '--name', 'Bright copy')[0] == 0
    a, b = json.loads(cli(lib, 'show', 'VELVIA.JSN')[1]), json.loads(cli(lib, 'show', 'VELVIA2.JSN')[1])
    assert b['name'] == 'Bright copy' and {k: v for k, v in a.items() if k != 'name'} == {k: v for k, v in b.items() if k != 'name'}


def test_delete_needs_confirmation_and_refuses_favorites(lib):
    code, out = cli(lib, 'delete', 'MONO.JSN')
    assert code == 2 and '--yes' in out and 'MONO.JSN' in cli(lib, 'list')[1]
    assert cli(lib, 'pin', 'MONO.JSN', 'C2')[0] == 0
    assert cli(lib, 'delete', 'MONO.JSN', '--yes')[0] == 2
    assert cli(lib, 'unpin', 'C2')[0] == 0
    assert cli(lib, 'delete', 'MONO.JSN', '--yes')[0] == 0 and 'MONO.JSN' not in cli(lib, 'list')[1]


def test_pin_unpin_and_favorites(lib):
    assert cli(lib, 'pin', 'VELVIA.JSN', 'C1')[0] == 0 and cli(lib, 'pin', 'CARD.JSN', 'c7')[0] == 0
    assert cli(lib, 'favorites')[1].splitlines() == ['C1 VELVIA.JSN', 'C7 CARD.JSN']
    assert cli(lib, 'pin', 'VELVIA.JSN', 'C8')[0] == 2 and cli(lib, 'pin', 'NOPE.JSN', 'C2')[0] == 2
    assert cli(lib, 'unpin', 'C1')[0] == 0 and cli(lib, 'favorites')[1].splitlines() == ['C7 CARD.JSN']


def test_hidden_recipes(lib):
    assert cli(lib, 'hide', 'CARD.JSN')[0] == 0
    assert 'CARD.JSN' not in cli(lib, 'list')[1] and cli(lib, 'list', '--hidden')[1].split()[0] == 'CARD.JSN'
    assert cli(lib, 'unhide', 'CARD.JSN')[0] == 0 and 'CARD.JSN' in cli(lib, 'list')[1]


def test_missing_card_film_report(lib):
    code, out = cli(lib, 'missing')
    assert code == 1 and out.strip() == 'CARD.JSN 202.JSN'
    film = lib.parent / '202.JSN'
    film.write_text(json.dumps({'name': 'Base pro-neg-std', 'base': 'pro-neg-std'}))
    assert cli(lib, 'add-card-film', str(film))[0] == 0
    assert cli(lib, 'missing') == (0, '')


def test_export_is_deterministic_and_import_round_trips(lib, tmp_path):
    cli(lib, 'pin', 'VELVIA.JSN', 'C1')
    a, b = tmp_path / 'a.json', tmp_path / 'b.json'
    assert cli(lib, 'export', str(a))[0] == 0 and cli(lib, 'export', str(b))[0] == 0
    assert a.read_bytes() == b.read_bytes() == lib.read_bytes()
    other = tmp_path / 'other.json'
    cli(other, 'init')
    assert cli(other, 'import', str(a), '--favorites')[0] == 0
    assert L.Library.loads(other.read_text()).dumps() == L.Library.loads(a.read_text()).dumps()


def test_import_refuses_conflicts_and_skips_identical(lib, tmp_path):
    copy = tmp_path / 'copy.json'
    cli(lib, 'export', str(copy))
    code, out = cli(lib, 'import', str(copy))
    assert code == 0 and 'skipped 3 identical' in out
    cli(lib, 'edit', 'VELVIA.JSN', '--set', 'color=2')
    code, out = cli(lib, 'import', str(copy))
    assert code == 2 and 'VELVIA.JSN' in out


def test_exchange_import_and_export_stay_compatible(tmp_path):
    path = tmp_path / 'lib.json'
    cli(path, 'init')
    assert cli(path, 'import', str(EXCHANGE), '--favorites')[0] == 0
    out = tmp_path / 'exchange.json'
    assert cli(path, 'export-exchange', str(out))[0] == 0
    doc = json.loads(out.read_text())
    original = json.loads(EXCHANGE.read_text())
    assert X.validate(doc) and doc['slots'] == original['slots'] and doc['recipes'] == original['recipes']
    assert doc['card_films'] == original['card_films']


def test_writes_are_atomic_and_leave_no_temporary_files(lib):
    cli(lib, 'pin', 'VELVIA.JSN', 'C3')
    assert sorted(p.name for p in lib.parent.iterdir()) == ['library.json']


def test_library_file_stays_a_valid_m39_document(lib):
    doc = json.loads(lib.read_text())
    assert doc['schema'] == L.SCHEMA
    L.Library.from_doc(doc)
