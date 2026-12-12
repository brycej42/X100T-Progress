# SPDX-License-Identifier: GPL-2.0-or-later
"""M49 host tier: the native recipe library (X100T_M49_NATIVE_RECIPES.md, X100T_M49_RECIPE_STORAGE.md) and the
capture-time Exif findings (X100T_M49_RECIPE_EXIF.md). Source contracts, the test cards and recorded-run evidence in
reports/m49-prov; no emulator run, no camera."""
import json
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import card_exchange, custom_run, fx_menu  # noqa: E402
from x100t_dev.recipe_editor import Recipe  # noqa: E402

P = DEV / 'reports/m49-prov'
LIBRARY, EXIF, INVENTORY = (json.loads((P / n).read_text(encoding='utf-8')) for n in ('library.json', 'exif.json', 'feature_inventory.generated.json'))
CARD = json.loads((P / 'cards/library.json').read_text())
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text()
DIRECTORY = (DEV / 'mod/x100t_fx_directory.c').read_text()


# ---------------- menu and storage contract ----------------
def test_recipes_row_follows_film_effects_with_bounded_choices():
    assert fx_menu.RECIPES_LABEL == 'RECIPES' and fx_menu.RECIPE_SETTING == 0x3e8
    assert fx_menu.LIBRARY_MAX == 32 and fx_menu.LIBRARY_LABEL_CHARS == 27
    assert custom_run.RECIPES_ROW == custom_run.FILM_EFFECTS_ROW + 1
    assert (DEV / 'adapted/x100t/icons/recipes.gvff').is_file()


def test_mod_and_menu_agree_on_the_limits():
    assert '#define LIBRARY_MAX 32' in RECIPES and '#define LIBRARY_MAX 32' in DIRECTORY
    assert '#define LIBRARY_LABEL_CHARS 27' in RECIPES
    assert 'library[LIBRARY_MAX]' in RECIPES and 'names[LIBRARY_MAX][NAME_CHARS]; } recipe_listing;' in DIRECTORY


def test_recipe_setting_has_no_value_and_ignores_writes():
    entry = (DEV / 'mod/x100t_still_entry.S').read_text()
    for name in ('x100t_read_entry', 'x100t_write_entry', 'x100t_apply_entry', 'x100t_translate_entry'):
        body = entry[entry.index(name + ':'):]
        body = body[:body.index('1:')]
        # M57 correction: one table lookup (SLOT) gives the action-row kind 0xfe for the recipe rows (0x3e8-0x3eb).
        assert 'SLOT r' in body and 'cmp r12, #0xfe' in body
        if name == 'x100t_translate_entry':
            # M73 correction (2026-12-08, X100T_M73_RECIPE_IMPROVEMENTS.md): the translation (the list's cursor) asks
            # x100t_fx_action_value, which gives RECIPES the active recipe's position and every other recipe row 0.
            assert 'bne 2f' in body and 'mov r0, r2' in body and 'bl x100t_fx_action_value' in body
        else:
            assert 'moveq r0, #0' in body and 'bxeq lr' in body
    assert 'P, P, P, P, P, P, P, P' in (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert '0, 1, 2, 3, 4, 5, 6, 7, A, A, A, A,' in (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert 'setting == FX_RECIPE_SETTING' in (DEV / 'mod/x100t_fx_settings.c').read_text()


def test_apply_is_all_or_nothing_and_only_on_ok():
    body = RECIPES[RECIPES.index('int fx_library_apply('):]
    body = body[:body.index('\n}\n')]
    assert body.index('fx_recipe_apply_stock(recipe)') < body.index('fx_settings_changed(i, recipe->values[i])')
    settings = (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert "(event & 0xff) == 0x11 && (((unsigned int)event >> 16) & 0xff) == 0x1f && report[3] == FX_RECIPE_SETTING" in settings


def test_library_keeps_only_fully_applicable_recipes():
    body = RECIPES[RECIPES.index('static void parse_library(void)\n{'):]
    body = body[:body.index('\n}\n')]
    assert 'candidate.partial' in body and 'parse_into(&candidate, &count)' in body
    assert 'x100t_fx_recipe_status' not in body           # slot counters stay as before


def test_listing_keeps_the_first_32_by_name():
    assert 'name_before(name, recipe_listing.names[at])' in DIRECTORY and 'extension(name + dot + 1, "JSN")' in DIRECTORY


# ---------------- the test cards ----------------
def test_library_card_is_what_the_host_tools_write():
    doc = card_exchange.export({k: v for k, v in CARD.items() if not k.startswith('FUJIMOD/RECIPES/') or
                                k.split('/')[-1] in ('A_PROV.JSN', 'B_CC.JSN', 'C_ACROS.JSN', 'D_CARD.JSN', 'E_VELV.JSN',
                                                     'F_LONG.JSN', 'G_DUP1.JSN', 'G_DUP2.JSN', 'H_ALL.JSN')})
    spec = card_exchange.to_card_spec(doc)
    for path, text in spec.items():
        assert CARD[path] == text
    assert json.loads(CARD['FUJIMOD/SETTINGS.JSN'])['recipes'] == {'c2': 'B_CC.JSN', 'c5': 'H_ALL.JSN'}


@pytest.mark.parametrize('name', ['X_BAD.JSN', 'X_TRUNC.JSN', 'X_VER.JSN', 'X_PART.JSN', 'X_MISS.JSN'])
def test_bad_card_files_are_refused_by_the_host_editor_too(name):
    text = CARD['FUJIMOD/RECIPES/' + name]
    try:
        obj = json.loads(text)
    except ValueError:
        return
    if name == 'X_MISS.JSN':
        assert obj['film_simulation'] == '205.JSN' and '205.JSN' not in [p.split('/')[-1] for p in CARD if 'FILMS' in p]
        return
    if name == 'X_PART.JSN':
        assert obj['exposure_compensation_thirds'] == 3       # valid on the host, applied nowhere on this body
        return
    with pytest.raises(ValueError):
        Recipe.from_json(obj)


# ---------------- recorded behavior ----------------
@pytest.mark.parametrize('check', sorted(LIBRARY['checks']))
def test_recorded_library_behavior(check):
    assert LIBRARY['checks'][check] is True


def test_library_counts_on_the_card():
    browse = LIBRARY['runs']['m49-lib-browse']
    assert (browse['listed'], browse['loaded'], browse['refused'], browse['partial'], browse['rows']) == (15, 10, 4, 1, 10)
    many = LIBRARY['runs']['m49-lib-many']
    assert (many['listed'], many['beyond'], many['rows']) == (32, 8, 32)


# ---------------- capture-time Exif ----------------
def test_exif_header_is_one_contiguous_jpeg_in_dram():
    contiguous = EXIF['contiguous']
    assert contiguous['ram_equal_prefix'] == contiguous['file_bytes'] > 1_000_000
    for run, hits in EXIF['scans'].items():
        assert len(hits) == 1 and hits[0]['length'] == 65468 and hits[0]['makernote'] and hits[0]['soi_before']
        assert hits[0]['after'].startswith('ffe2')        # APP2 follows APP1 at once


def test_exif_capacity_is_not_claimed():
    assert EXIF['allocation'].startswith('not identified')
    assert set(EXIF['tag_builder_candidate']['tags']) >= {'MakerNote', 'ExifIFD', 'UserComment'}


# ---------------- inventory ----------------
def test_inventory_keeps_65_entries():
    assert INVENTORY['milestone'] == 'M49' and INVENTORY['total'] == 65 == len(INVENTORY['features'])
    assert sum(INVENTORY['counts'].values()) == 65 and INVENTORY['counts']['HARDWARE VERIFIED'] == 0


@pytest.mark.parametrize('name, status', [('RECIPE IN EXIF', 'HOST ONLY'), ('NOISE REDUCTION modes', 'BLOCKED'),
                                          ('CLARITY', 'EMULATOR VERIFIED')])
def test_inventory_status(name, status):
    assert next(r for r in INVENTORY['features'] if r['name'] == name)['status'] == status


def test_library_entry_names_native_and_host_parts():
    row = next(r for r in INVENTORY['features'] if r['name'].startswith('Recipes: library'))
    assert row['status'] == 'EMULATOR PARTIAL' and re.search(r'32', row['limitations']) and '255' in row['limitations']
