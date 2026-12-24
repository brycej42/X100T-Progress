# SPDX-License-Identifier: GPL-2.0-or-later
"""M50 host tier: native recipe saving and favorites, card film correctness and the capture metadata findings
(X100T_M50_NATIVE_RECIPE_MANAGEMENT.md, X100T_M50_CARD_FILM_CORRECTNESS.md, X100T_M50_CAPTURE_METADATA.md). Source
contracts and recorded-run evidence in reports/m50-prov; no emulator run, no camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import custom_run, fx_menu  # noqa: E402

P = DEV / 'reports/m50-prov'
EVIDENCE = json.loads((P / 'm50.json').read_text())
FILMS = json.loads((P / 'card-films.json').read_text())
INVENTORY = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text()
SETTINGS = (DEV / 'mod/x100t_fx_settings.c').read_text()


def body(source, head):
    text = source[source.index(head):]
    return text[:text.index('\n}\n')]


# ---------------- contracts ----------------
def test_rows_follow_recipes_on_shooting_six():
    assert (custom_run.RECIPES_ROW, custom_run.SAVE_ROW) == (36, 37)
    assert fx_menu.SAVE_LABEL == 'SAVE CURRENT SETTINGS' and fx_menu.FAVORITES_LABEL == 'FAVORITE RECIPES'
    assert fx_menu.FAVORITE_SETTING == 0x3e9 and fx_menu.RECIPE_SETTING == 0x3e8
    assert set(fx_menu.SAVE_TEXTS) == {0x535, *range(0x536, 0x53d)}


def test_save_never_replaces_a_file():
    probe = body(RECIPES, 'static void save_probed(int status, int value)')
    assert 'save_done(SAVE_EXISTS)' in RECIPES and 'storage_entry_async(save_probe_closed' in probe
    run = body(RECIPES, 'void fx_recipe_save_run(void (*done)(void))')
    assert 'storage_open_file_async(save_probed, path, 0)' in run          # a read probe before any write
    assert run.index('storage_check_media_ready') < run.index('serialize(save_number)')


def test_a_saved_recipe_joins_only_after_read_back():
    verified = body(RECIPES, 'static void save_verified(int status)')
    assert verified.index('text[i] != save_text[i]') < verified.index('insert_saved(&candidate, count)')
    assert 'parse_into(&candidate, &count)' in verified and 'candidate.partial' in verified


def test_favorites_rewrite_only_the_recipes_member_and_verify():
    rewrite = body(RECIPES, 'static unsigned int fav_rewrite(int have_text)')
    # M87 correction (2026-12-23): the same writer keeps C1-C7 names, so the member is chosen by the save (X100T_M87_CUSTOM_PROFILE_NAMES.md);
    # a favorite's is still "recipes".
    assert '#define FAV_MEMBER (fav_naming ? "custom_names" : "recipes")' in RECIPES and '#define FAV_MEMBER "recipes"' in RECIPES
    assert 'exact(&tokens[k], FAV_MEMBER)' in rewrite and 'tokens[value].start' in rewrite and 'tokens[value].end' in rewrite
    verified = body(RECIPES, 'static void fav_verified(int status)')
    assert verified.index('text[i] != save_text[i]') < verified.index('fav_applied()')


def test_card_writes_wait_for_an_idle_store():
    tick = body(SETTINGS, 'void fx_settings_tick(void)')
    assert tick.index('STORE_LOAD_PENDING') < tick.index('fx_recipe_save_pending()') < tick.index('fx_favorite_pending()')
    assert 'SAVING_RECIPE' in tick


def test_reset_keeps_touching_only_live_values():
    ok = body(SETTINGS, 'int x100t_fx_confirm_ok(int machine, int event)')
    assert 'fx_settings_changed(i, 0)' in ok and 'sets[' not in ok


# ---------------- card films ----------------
@pytest.mark.parametrize('pair', ['card200 vs cc', 'card201 vs pnh', 'card203 vs eterna', 'card204 vs cneg'])
def test_base_only_card_films_match_their_base_on_the_scene(pair):
    assert FILMS['pairs'][pair]['equal']


def test_card_film_200_is_not_provia_on_the_scene():
    assert not FILMS['pairs']['card200 vs provia']['equal'] and FILMS['pairs']['card200 vs provia']['max'] > 0
    assert FILMS['films']['card200'] == 24 and FILMS['films']['cc'] == 13


# ---------------- recorded behavior ----------------
@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


# ---------------- inventory ----------------
def test_inventory_keeps_65_entries():
    assert INVENTORY['milestone'] == 'M50' and INVENTORY['total'] == 65 == len(INVENTORY['features'])
    assert sum(INVENTORY['counts'].values()) == 65 and INVENTORY['counts']['HARDWARE VERIFIED'] == 0


@pytest.mark.parametrize('name, status', [('RECIPE IN EXIF', 'HOST ONLY'), ('NOISE REDUCTION modes', 'BLOCKED'),
                                          ('CLARITY', 'EMULATOR VERIFIED')])
def test_inventory_status(name, status):
    assert next(r for r in INVENTORY['features'] if r['name'] == name)['status'] == status
