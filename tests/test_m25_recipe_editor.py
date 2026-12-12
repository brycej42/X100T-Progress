# SPDX-License-Identifier: GPL-2.0-or-later
"""M25 Gate 6: acceptance tests for the host-only recipe editor (src/x100t_dev/recipe_editor.py).

Independent oracle: the emulator mod's own card parser (mod/x100t_fx_recipes.c), compiled for the host with
AddressSanitizer and UBSan through tests/host/parser_host.c. Every file the editor saves must load there, and
every invalid edit must be refused by both the editor and the parser. Host only: no ARM, no camera."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from x100t_dev import recipe_editor as E

DEV = Path(__file__).resolve().parents[1]
ROOT = DEV.parents[1]
MOD = Path(os.environ.get('X100T_PARSER_MOD', DEV / 'mod'))
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/parser-host-m25'
PARSER_SOURCE = MOD / 'x100t_fx_recipes.c'


@pytest.fixture(scope='module')
def host():
    from x100t_dev import film_sources
    WORK.mkdir(parents=True, exist_ok=True)
    source = WORK / 'film-sources.gen.c'
    source.write_text(film_sources.source_text(film_sources.all_rows()))
    exe = WORK / 'parser_host.exe'
    jsmn = next((ROOT / '.tools/x100t-dev/adapted').rglob('jsmn.h'), None) or next((ROOT / 'decomp/mods').rglob('jsmn.h'))
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1',
                           '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                           '-Wno-int-to-pointer-cast', '-Wno-pointer-to-int-cast', '-Wno-int-conversion',
                           f'-I{MOD}', f'-I{jsmn.parent}', str(DEV / 'tests/host/parser_host.c'), str(source), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def parse(host, kind, path):
    done = subprocess.run([str(host), 'case', kind, str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    return dict(zip(('assigned', 'loaded', 'refused', 'skipped', 'films', 'films_refused', 'partial'),
                    map(int, done.stdout.split())))


def parse_body(host, body, name='m25case.jsn'):
    path = WORK / name
    path.write_text(body if isinstance(body, str) else json.dumps(body))
    return parse(host, 'recipe', path)


NATIVE = E.Recipe(name='Kodachrome-ish', film_simulation='Classic Chrome', dynamic_range='DR400',
                  white_balance='Kelvin', wb_kelvin=5600, white_balance_red=2, white_balance_blue=-3,
                  highlight=-1, shadow=2, color=1, sharpness=-2, high_iso_nr=-2, iso=3200,
                  author='Bryce', description='native X100T settings only')
MOD_RECIPE = E.Recipe(name='Eterna grain', film_simulation='Eterna', white_balance='Daylight', iso=800,
                      effects=dict(grain_roughness='Strong', grain_size='Large', color_chrome_effect='Weak',
                                   color_chrome_fx_blue='Off', halation_strength='Medium', halation_color='Warm'))


# ---- the editor's tables track the parser source (drift detector, independent extraction) ----
def _c_choices(name):
    text = PARSER_SOURCE.read_text()
    m = re.search(r'static const struct choice %s\[\] = \{(.*?)\{0, 0\}' % name, text, re.S)
    assert m, name
    return [(a, int(b)) for a, b in re.findall(r'\{"([^"]+)",\s*(-?\w+)\}', m.group(1).replace('WB_KELVIN_INPUT', '10'))]


def test_film_table_matches_parser_source():
    assert {n: v for n, v in _c_choices('films')} == {n: v for n, (v, _) in E.FILMS.items()}


def test_dr_wb_effect_tables_match_parser_source():
    assert [n for n, _ in _c_choices('dynamic_ranges')] == list(E.DYNAMIC_RANGES)
    assert [n for n, _ in _c_choices('white_balances')] == list(E.WHITE_BALANCES)
    assert tuple(n for n, _ in _c_choices('levels')) == E.EFFECTS['grain_roughness'] == E.EFFECTS['color_chrome_effect']
    assert tuple(n for n, _ in _c_choices('sizes')) == E.EFFECTS['grain_size']
    assert tuple(n for n, _ in _c_choices('strengths')) == E.EFFECTS['halation_strength']
    assert tuple(n for n, _ in _c_choices('colors')) == E.EFFECTS['halation_color']


def test_iso_and_kelvin_tables_match_parser_source():
    text = PARSER_SOURCE.read_text()
    iso = re.search(r'iso_values\[\] = \{(.*?)\{0, 0\}', text, re.S).group(1)
    assert tuple(int(a) for a, _ in re.findall(r'\{(\d+), (\d+)\}', iso)) == E.ISOS
    kel = re.search(r'kelvins\[31\] = \{(.*?)\};', text, re.S).group(1)
    assert tuple(int(x) for x in re.findall(r'\d+', kel)) == E.KELVINS


# ---- valid recipes load in the real parser ----
@pytest.mark.parametrize('recipe', [NATIVE, MOD_RECIPE, E.Recipe(name='Plain')], ids=['native', 'mod', 'defaults'])
def test_editor_output_loads_in_real_parser(host, recipe):
    got = parse_body(host, recipe.dumps())
    assert got['loaded'] == 1 and got['refused'] == 0, got


def test_every_native_film_loads(host):
    for film, (_, native) in E.FILMS.items():
        got = parse_body(host, E.Recipe(name='F', film_simulation=film).dumps())
        assert got['loaded'] == 1, (film, got)


# ---- invalid edits: refused by the editor AND by the parser ----
BAD = [('highlight', 3), ('shadow', -3), ('iso', 300), ('white_balance_red', 10), ('white_balance_blue', -10),
       ('film_simulation', 'Superia'), ('dynamic_range', 'DR800'), ('white_balance', 'Ambience Priority'),
       ('grain_roughness', 'Medium'), ('halation_color', 'Blue'), ('exposure_compensation_thirds', 10),
       ('name', 'N' * 64), ('mystery_key', 1)]


@pytest.mark.parametrize('key,value', BAD, ids=[k for k, _ in BAD])
def test_invalid_edit_refused_by_editor_and_parser(host, key, value):
    body = NATIVE.to_json()
    body[key] = value
    with pytest.raises(E.RecipeError):
        E.Recipe.from_json(body)
    assert parse_body(host, json.dumps(body))['loaded'] == 0


# 2026-12-08, M72: -1.5 was this test's unsupported value until M72 added half-step HIGHLIGHT and SHADOW TONE
# (X100T_M72_TONE_RECIPE_COMPATIBILITY.md). Every other fraction stays refused by both, never rounded; half steps now
# load in both and remain refused as native X100T values.
@pytest.mark.parametrize('value', ['-1.25', '1.7', '0.05', '2.5', '1.55'])
def test_non_integer_tone_refused_by_both(host, value):
    body = json.dumps(NATIVE.to_json()).replace('"highlight": -1', '"highlight": ' + value)
    assert value in body
    with pytest.raises(E.RecipeError):
        E.Recipe.from_json(json.loads(body))
    assert parse_body(host, body)['loaded'] == 0


def test_half_step_tone_accepted_by_both(host):
    body = json.dumps(NATIVE.to_json()).replace('"highlight": -1', '"highlight": -1.5')
    assert '-1.5' in body
    recipe = E.Recipe.from_json(json.loads(body))
    assert recipe.highlight == -1.5
    with pytest.raises(E.RecipeError):
        recipe.validate(native_only=True)
    assert parse_body(host, body)['loaded'] == 1


def test_wrong_kelvin_step_refused_by_both(host):
    body = NATIVE.to_json()
    body['wb_kelvin'] = 2600
    with pytest.raises(E.RecipeError):
        E.Recipe.from_json(body)
    assert parse_body(host, json.dumps(body))['loaded'] == 0


# ---- exposure compensation: parsed but not applied on this body ----
def test_exposure_compensation_is_flagged_not_applied(host):
    r = E.Recipe(name='EC', exposure_compensation_thirds=-3)
    assert r.capabilities()['not_applied_on_x100t'] == ['exposure_compensation_thirds']
    got = parse_body(host, r.dumps())
    assert got['loaded'] == 1 and got['partial'] == 1


# ---- native vs emulator-mod labelling ----
def test_native_only_refuses_mod_film_and_effects():
    with pytest.raises(E.RecipeError, match='emulator-mod film'):
        E.Recipe(name='x', film_simulation='Eterna').validate(native_only=True)
    with pytest.raises(E.RecipeError, match='emulator-mod effect'):
        E.Recipe(name='x', effects=dict(grain_roughness='Weak')).validate(native_only=True)
    NATIVE.validate(native_only=True)


def test_capabilities_label_mod_features():
    caps = MOD_RECIPE.capabilities()
    assert caps['film'] == 'emulator-mod' and set(caps['effects'].values()) == {'emulator-mod'}
    assert NATIVE.capabilities()['film'] == 'native'


def test_editor_is_stricter_on_kelvin_pairing():
    with pytest.raises(E.RecipeError):
        E.Recipe(name='k', white_balance='Kelvin').validate()
    with pytest.raises(E.RecipeError):
        E.Recipe(name='k', white_balance='Daylight', wb_kelvin=5600).validate()


# ---- persistence, slot isolation, assignment file ----
def test_save_reload_roundtrip_and_deterministic(tmp_path):
    card = E.CardLayout(tmp_path)
    card.save(1, 'NATIVE.JSN', NATIVE)
    assert card.load(1) == NATIVE
    first = (card.recipes / 'NATIVE.JSN').read_bytes()
    card.save(1, 'NATIVE.JSN', card.load(1))
    assert (card.recipes / 'NATIVE.JSN').read_bytes() == first


def test_slot_isolation(tmp_path):
    card = E.CardLayout(tmp_path)
    for n in range(1, 8):
        card.save(n, 'R%d.JSN' % n, E.Recipe(name='R%d' % n, highlight=(n % 5) - 2))
    before = {p.name: p.read_bytes() for p in card.recipes.iterdir()}
    table_before = card.assignments()
    card.save(3, 'R3.JSN', E.Recipe(name='R3 edited', film_simulation='Velvia', shadow=2))
    after = {p.name: p.read_bytes() for p in card.recipes.iterdir()}
    assert {k: v for k, v in after.items() if k != 'R3.JSN'} == {k: v for k, v in before.items() if k != 'R3.JSN'}
    assert after['R3.JSN'] != before['R3.JSN']
    assert card.assignments() == table_before
    assert card.load(3).name == 'R3 edited' and card.load(2).name == 'R2'


def test_assignment_file_accepted_by_real_parser(host, tmp_path):
    card = E.CardLayout(tmp_path)
    for n in range(1, 8):
        card.save(n, 'S%d.JSN' % n, E.Recipe(name='S%d' % n))
    assert parse(host, 'assign', card.settings)['assigned'] == 7
    for n in range(1, 8):
        assert parse(host, 'recipe', card.recipes / ('S%d.JSN' % n))['loaded'] == 1


def test_refused_save_writes_nothing(tmp_path):
    card = E.CardLayout(tmp_path)
    with pytest.raises(E.RecipeError):
        card.save(1, 'BAD.JSN', E.Recipe(name='bad', highlight=5))
    with pytest.raises(E.RecipeError):
        card.save(8, 'OK.JSN', E.Recipe(name='ok'))
    with pytest.raises(E.RecipeError):
        card.save(1, '../escape.JSN', E.Recipe(name='ok'))
    assert not card.settings.exists() and not any(tmp_path.rglob('*.JSN'))


def test_writes_stay_inside_root(tmp_path):
    root = tmp_path / 'card'
    E.CardLayout(root).save(2, 'IN.JSN', NATIVE)
    written = [p for p in tmp_path.rglob('*') if p.is_file()]
    assert written and all(root in p.parents for p in written)
