# SPDX-License-Identifier: GPL-2.0-or-later
"""Card parsers, compiled for the host with AddressSanitizer and UBSan. Host evidence only: no ARM, no camera."""
import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest

DEV = Path(__file__).resolve().parents[1]
ROOT = DEV.parents[1]
MOD = Path(os.environ.get('X100T_PARSER_MOD', DEV / 'mod'))
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/parser-host'
FIXTURE = ROOT / 'decomp/mods/card-films/tests/fixtures/212CNCV3.JSN'
GOOD = dict(v=1, name='N', film_simulation='Velvia', color=2, white_balance='Daylight', white_balance_red=3, highlight=1.0)
FILM = dict(name='F', base='velvia', matrix=[1024, 0, 0, 0, 1024, 0, 0, 0, 1024])


@pytest.fixture(scope='module')
def host():
    from x100t_dev import film_sources
    WORK.mkdir(parents=True, exist_ok=True)
    source = WORK / 'film-sources.gen.c'
    source.write_text(film_sources.source_text(film_sources.all_rows()))
    exe = WORK / 'parser_host.exe'
    jsmn = next((ROOT / '.tools/x100t-dev/adapted').rglob('jsmn.h'), None) or next((ROOT / 'decomp/mods').rglob('jsmn.h'))
    done = subprocess.run([str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-g', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                    '-Wno-int-to-pointer-cast', '-Wno-pointer-to-int-cast', '-Wno-int-conversion',
                    f'-I{MOD}', f'-I{jsmn.parent}', str(DEV / 'tests/host/parser_host.c'), str(source), '-o', str(exe)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in BIN.glob('libclang_rt.asan*.dll'):
        shutil.copy2(runtime, WORK)
    for runtime in BIN.glob('libunwind.dll'):
        shutil.copy2(runtime, WORK)
    return exe


def parse(host, kind, body, name='case.jsn'):
    path = WORK / name
    path.write_bytes(body if isinstance(body, bytes) else json.dumps(body).encode())
    done = subprocess.run([str(host), 'case', kind, str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    return dict(zip(('assigned', 'loaded', 'refused', 'skipped', 'films', 'films_refused', 'partial'), map(int, done.stdout.split())))


def recipe(**keys):
    return {**GOOD, **keys}


def without(source, key):
    return {k: v for k, v in source.items() if k != key}


def test_good_recipe_and_film_load(host):
    assert parse(host, 'recipe', GOOD)['loaded'] == 1
    assert parse(host, 'film', FILM)['films'] == 1


def test_film_needs_no_groups_with_a_base_or_default(host):
    assert parse(host, 'film', dict(name='B', base='classic-chrome'))['films'] == 1
    assert parse(host, 'film', dict(name='D'))['films'] == 1


def test_third_party_film_loads_unedited(host):
    assert parse(host, 'film', FIXTURE.read_bytes())['films'] == 1


def test_recipe_without_film_is_jake_valid(host):
    assert parse(host, 'recipe', without(GOOD, 'film_simulation'))['loaded'] == 1


def test_pending_keys_mark_partial(host):
    # Milestone 09: an empty stock_choices requests nothing, so only the exposure key is skipped.
    result = parse(host, 'recipe', recipe(iso=400, exposure_compensation_thirds=1, stock_choices=dict()))
    assert (result['loaded'], result['skipped'], result['partial']) == (1, 1, 1)


# stock_choices: Jake's named extensions. None has an owner on this body: kept, never applied.
JAKE_EXTENSIONS = (dict(setting='noise_reduction', value='luma_off'), dict(setting='film_simulation', value='eterna'),
                   dict(setting='image_quality', value='ultra_fine'), dict(setting='control_ring', value=''),
                   dict(setting='advanced_mode', value='pro_low_light'), dict(setting='film_bracket_1', value='', stock=3))


@pytest.mark.parametrize('choices', (dict(), dict(values=[])))
def test_stock_choices_without_entries_request_nothing(host, choices):
    result = parse(host, 'recipe', recipe(stock_choices=choices))
    assert (result['loaded'], result['skipped'], result['partial']) == (1, 0, 0)


@pytest.mark.parametrize('entry', JAKE_EXTENSIONS)
def test_stock_choice_entries_are_kept_and_partial(host, entry):
    result = parse(host, 'recipe', recipe(stock_choices=dict(values=[entry])))
    assert (result['loaded'], result['skipped'], result['partial']) == (1, 1, 1)


def test_six_entries_and_63_characters_are_the_limits(host):
    entries = [dict(setting=f'ext{i}' + 'x' * 59, value='v' * 63, stock=65535) for i in range(6)]
    assert parse(host, 'recipe', recipe(stock_choices=dict(values=entries)))['loaded'] == 1


def test_film_preference_beside_the_film_field_is_not_a_contradiction(host):
    body = recipe(film_simulation='Provia', stock_choices=dict(values=[dict(setting='film_simulation', value='eterna')]))
    assert parse(host, 'recipe', body)['loaded'] == 1


REFUSED_CHOICES = {
    'number': 5, 'array': [], 'string': 'x', 'null': None, 'extra key': dict(values=[], current=[]),
    'values object': dict(values={}), 'seven entries': dict(values=[dict(setting=f's{i}') for i in range(7)]),
    'item not object': dict(values=['noise_reduction']), 'no setting': dict(values=[dict(value='x')]),
    'empty setting': dict(values=[dict(setting='')]), 'long setting': dict(values=[dict(setting='s' * 64)]),
    'long value': dict(values=[dict(setting='s', value='v' * 64)]), 'setting number': dict(values=[dict(setting=1)]),
    'value number': dict(values=[dict(setting='s', value=1)]), 'stock negative': dict(values=[dict(setting='s', stock=-1)]),
    'stock large': dict(values=[dict(setting='s', stock=65536)]), 'stock fraction': dict(values=[dict(setting='s', stock=1.5)]),
    'stock string': dict(values=[dict(setting='s', stock='1')]), 'extra field': dict(values=[dict(setting='s', address=4096)]),
    'duplicate': dict(values=[dict(setting='s'), dict(setting='s')]),
    'repeated field': b'{"setting": "s", "setting": "t"}',
}


@pytest.mark.parametrize('name', sorted(REFUSED_CHOICES))
def test_malformed_stock_choices_refuse_the_file(host, name):
    value = REFUSED_CHOICES[name]
    if isinstance(value, bytes):
        body = json.dumps(recipe(stock_choices=dict(values=['@']))).replace('"@"', value.decode()).encode()
    else:
        body = recipe(stock_choices=value)
    result = parse(host, 'recipe', body)
    assert (result['loaded'], result['refused']) == (0, 1), name


@pytest.mark.parametrize('field', ('iso', 'dynamic_range', 'white_balance', 'wb_kelvin', 'white_balance_red', 'high_iso_nr', 'color',
                                   'exposure_compensation_thirds', 'auto_iso1', 'grain_roughness', 'clarity', 'stock_choices'))
def test_stock_choice_naming_a_dedicated_field_refuses_the_file(host, field):
    result = parse(host, 'recipe', recipe(stock_choices=dict(values=[dict(setting=field, value='800')])))
    assert (result['loaded'], result['refused']) == (0, 1)


def test_stock_choices_never_reach_a_setting_write():
    source = (MOD / 'x100t_fx_recipes.c').read_text(encoding='utf8')
    body = source[source.index('static int stock_choices_entries'):source.index('static int recipe_layer')]
    for call in ('profile_write', 'recipe_write', '0x8a9bb8', 'apply_setting', '0x10810bc', '*(volatile'):
        assert call not in body
    apply = source[source.index('int fx_recipe_apply_stock'):]
    apply = apply[:apply.index(chr(10) + '}' + chr(10))]
    assert 'retained_choices' not in apply and 'stock_choice' not in apply
    assert source.count('retained_choices') == 1


ISO_VALUES = (100, 200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 6400, 12800, 25600, 51200)


@pytest.mark.parametrize('value', ISO_VALUES)
def test_manual_iso_is_complete_and_not_partial(host, value):
    result = parse(host, 'recipe', recipe(iso=value))
    assert (result['loaded'], result['skipped'], result['partial']) == (1, 0, 0)


@pytest.mark.parametrize('value', (-1, -2, -3))
def test_auto_iso_selection_is_applied_not_partial(host, value):
    result = parse(host, 'recipe', recipe(iso=value))
    assert (result['loaded'], result['skipped'], result['partial']) == (1, 0, 0)


@pytest.mark.parametrize('preset', [dict(), dict(base=200), dict(base=6400, maximum=400, min_shutter_denominator=4), dict(maximum=6400), dict(min_shutter_denominator=125),
                                    dict(base=800, maximum=3200, min_shutter_denominator=30)], ids=repr)
def test_auto_presets_this_body_offers(host, preset):
    for name in ('auto_iso1', 'auto_iso2', 'auto_iso3'):
        result = parse(host, 'recipe', recipe(**{name: preset}))
        assert (result['loaded'], result['partial']) == (1, 0), name


@pytest.mark.parametrize('preset', [dict(base=100), dict(base=160), dict(base=12800), dict(maximum=200), dict(maximum=500), dict(maximum=12800), dict(min_shutter_denominator=160),
                                    dict(min_shutter_denominator=500), dict(min_shutter_denominator=60.0), dict(base='800'), dict(speed=60), dict(base=800, base2=1), 5, [1], None],
                         ids=repr)
def test_auto_presets_this_body_lacks_refuse_the_file(host, preset):
    assert parse(host, 'recipe', recipe(auto_iso1=preset))['refused'] == 1


def test_auto_preset_repeated_keys_refused(host):
    assert parse(host, 'recipe', b'{"auto_iso1":{"base":200,"base":400}}')['refused'] == 1
    assert parse(host, 'recipe', b'{"auto_iso1":{"base":200},"auto_iso1":{"base":400}}')['refused'] == 1


@pytest.mark.parametrize('value', (0, -4, 64, 80, 125, 160, 10000, 51201, 123, 99999999999, '200', 200.0, 200.5, None, True, [200], dict(a=1)), ids=repr)
def test_iso_values_this_body_lacks_refuse_the_file(host, value):
    result = parse(host, 'recipe', recipe(iso=value))
    assert (result['loaded'], result['refused']) == (0, 1)


def test_iso_key_repeated_or_overridden(host):
    assert parse(host, 'recipe', b'{"iso":200,"iso":400}')['refused'] == 1
    assert parse(host, 'recipe', recipe(iso=64, overrides=dict(exr2=dict(iso=200))))['loaded'] == 1
    assert parse(host, 'recipe', recipe(iso=200, overrides=dict(exr2=dict(iso=64))))['refused'] == 1


def test_controls_this_body_lacks(host):
    neutral = parse(host, 'recipe', recipe(clarity=0, d_range_priority='Off'))
    assert (neutral['loaded'], neutral['partial']) == (1, 0)
    for body in (recipe(d_range_priority='Weak'), recipe(d_range_priority='Auto'), recipe(clarity='0'),
                 recipe(clarity=6), recipe(clarity=-6), recipe(clarity=1.5)):
        assert parse(host, 'recipe', body)['refused'] == 1


@pytest.mark.parametrize('clarity', [-5, -1, 1, 5])
def test_clarity_is_applied_since_m47(host, clarity):
    """M47 made clarity a body control (-5..+5, X100T_M47_ADVANCED_EFFECTS.md); before, only 0 was accepted."""
    result = parse(host, 'recipe', recipe(clarity=clarity))
    assert (result['loaded'], result['partial'], result['refused']) == (1, 0, 0)


# M72 correction (2026-12-08): 1.5 is a supported half step since M72 (X100T_M72_TONE_RECIPE_COMPATIBILITY.md); 1.25 is
# this test's unsupported value now.
def test_override_replaces_an_unsupported_value(host):
    good = recipe(highlight=1.25, overrides=dict(exr2=dict(highlight=1)))
    assert parse(host, 'recipe', good)['loaded'] == 1
    assert parse(host, 'recipe', recipe(highlight=1.25))['refused'] == 1
    assert parse(host, 'recipe', recipe(overrides=dict(exr2=dict(highlight=1.25))))['refused'] == 1


@pytest.mark.parametrize('body', [
    recipe(unknown=1), recipe(v=2), recipe(v='1'), recipe(name=1), recipe(name='x' * 64), recipe(author='x' * 128), recipe(description='x' * 512),
    recipe(source_url='x' * 256), recipe(color=3), recipe(color=-3), recipe(color='1'), recipe(color=1.0), recipe(color=None), recipe(color=[1]),
    recipe(sharpness=99999999999), recipe(highlight=2.5), recipe(highlight=3), recipe(high_iso_nr=4), recipe(white_balance='Auto (white priority)'),
    recipe(white_balance='Custom 3'), recipe(white_balance='daylight'), recipe(white_balance=1), recipe(dynamic_range='DR800'), recipe(dynamic_range='dr100'),
    recipe(wb_kelvin=7000), recipe(wb_kelvin='7100'), recipe(white_balance_red=10), recipe(white_balance_blue=-10), recipe(white_balance_blue=1.5),
    recipe(film_simulation='Nope'), recipe(film_simulation=3), recipe(film_simulation='200.JSN'), recipe(grain_roughness='weak'), recipe(overrides=1),
    recipe(overrides=dict(exr2=1)), recipe(overrides=dict(exr2=dict(unknown=1))), recipe(overrides=dict(exr2=dict(overrides=dict()))), [1, 2], 'text', 7,
], ids=lambda body: json.dumps(body)[-46:])
def test_recipe_refused(host, body):
    result = parse(host, 'recipe', body)
    assert (result['loaded'], result['refused']) == (0, 1)


@pytest.mark.parametrize('body', [
    b'', b'{', b'{"v":1', b'{"name":"x', b'{"name"}', b'{"name":}', b'{1:2}', b'{"color":01}', b'{"color":-}', b'{"color":1,"color":2}', b'{"color":1,"COLOR":2}',
    b'{"Color":1}', b'{"name":"\\q"}', b'{"name":"\\u12"}', b'{"a":' + b'[' * 500, b'[' * 3000, b'{"color":1}}', b'{"color":1},', b'\xff\xfe{}', b'{"color":1}{"color":2}', b'{"color":1,}', b'{"color":1 "shadow":1}', b'{"color":,1}', b'{,"color":1}', b'{"color"::1}',
], ids=lambda body: repr(body)[:30])
def test_malformed_recipe_text_refused(host, body):
    result = parse(host, 'recipe', body)
    assert result['loaded'] == 0


@pytest.mark.parametrize('body', [
    dict(FILM, base='nope'), dict(FILM, base=1), dict(FILM, icon='nope'), dict(FILM, name='x' * 28), dict(FILM, description='x' * 512), dict(FILM, extra=1),
    dict(FILM, matrix=[0] * 8), dict(FILM, matrix=[0] * 10), dict(FILM, matrix=[5000] + [0] * 8), dict(FILM, matrix='x'), dict(FILM, matrix=[[1]] * 9), dict(FILM, chroma=[1, 2, 3]),
    dict(FILM, luma=1), dict(FILM, luma=dict(bounds=[0, 0, 0])), dict(FILM, luma=dict(bounds=[9, 8, 7, 6])), dict(FILM, luma=dict(bounds=[0, 0, 0, 256])),
    dict(FILM, luma=dict(shift=[3000] * 5)), dict(FILM, luma=dict(gain=[1024] * 5)), dict(FILM, luma=dict(extra=[])),
    dict(FILM, tone_curve=1), dict(FILM, tone_curve=dict(extra=dict())), dict(FILM, tone_curve=dict(combined=1)), dict(FILM, tone_curve=dict(combined=dict(extra=1))),
    dict(FILM, tone_curve=dict(combined=dict(widths=[1] * 9))), dict(FILM, tone_curve=dict(combined=dict(widths=[9] * 9))), dict(FILM, tone_curve=dict(combined=dict(points=[17000] * 28))),
    dict(FILM, tone_curve=dict(combined=dict(table='nope'))), dict(FILM, tone_curve=dict(red=dict(points=[0] * 28))),
    dict(FILM, overrides=1), dict(FILM, overrides=dict(exr2=1)), dict(FILM, overrides=dict(exr2=dict(base='nope'))), dict(FILM, overrides=dict(exr2=dict(matrix=[1]))),
], ids=lambda body: json.dumps(body)[-46:])
def test_film_refused(host, body):
    result = parse(host, 'film', body)
    assert (result['films'], result['films_refused']) == (0, 1)


@pytest.mark.parametrize('body', [b'', b'{', b'{"name":"a","name":"b"}', b'{"Name":"a"}', b'[1,2]', b'{"name"}', b'{"matrix":[1,2'], ids=repr)
def test_malformed_film_text_refused(host, body):
    assert parse(host, 'film', body)['films'] == 0


def test_assignments_refuse_unsafe_names(host):
    good = dict(recipes=dict(c1='A.JSN', c7='KODACH00.JSN'))
    assert parse(host, 'assign', good)['assigned'] == 2
    bad = dict(recipes=dict(c1='..\\X.JSN', c2='A/B.JSN', c3='C:X.JSN', c4='', c5='TOOLONGNAME00.JSN', c6=3, c8='A.JSN', c0='A.JSN'))
    assert parse(host, 'assign', bad)['assigned'] == 0
    assert parse(host, 'assign', b'{"recipes":{"c1"}}')['assigned'] == 0
    assert parse(host, 'assign', b'{"recipes"}')['assigned'] == 0


def test_full_token_table_is_safe(host):
    assert parse(host, 'recipe', b'{"a":[' + b'1,' * 382 + b'1]}')['loaded'] == 0
    assert parse(host, 'film', b'{"name":[' + b'1,' * 381 + b'1],"x"}')['films'] == 0
    assert parse(host, 'assign', b'{"recipes":{' + b'"c1":"A",' * 190 + b'"c1"}}')['assigned'] >= 0


def test_mutation_fuzz(host):
    seeds = [WORK / 'seed-recipe.jsn', WORK / 'seed-film.jsn', WORK / 'seed-settings.jsn', WORK / 'seed-layer.jsn']
    seeds[0].write_text(json.dumps(recipe(iso=400, grain_roughness='Weak', wb_kelvin=7100, dynamic_range='DR200')))
    seeds[1].write_bytes(FIXTURE.read_bytes())
    seeds[2].write_text(json.dumps(dict(recipes=dict(c1='A.JSN', c2='B.JSN'), controls=dict(a=1))))
    seeds[3].write_text(json.dumps(dict(FILM, overrides=dict(exr2=dict(base='astia', luma=dict(gain=[1, 2, 3, 4, 5]))))))
    done = subprocess.run([str(host), 'fuzz', '0x5eed', os.environ.get('X100T_FUZZ', '200000'), *map(str, seeds)], capture_output=True, text=True, timeout=280)
    assert done.returncode == 0, done.stderr[-2500:]
    (WORK / 'fuzz.txt').write_text(done.stdout)
    assert done.stdout.startswith('ran ')


@pytest.mark.parametrize('value', (-9, -1, 0, 1, 9))
def test_exposure_compensation_is_validated_and_never_applied(host, value):
    result = parse(host, 'recipe', recipe(exposure_compensation_thirds=value))
    assert (result['loaded'], result['skipped'], result['partial']) == (1, 1, 1)


@pytest.mark.parametrize('value', (-10, 10, 1.5, '1', None, [1], True))
def test_exposure_compensation_outside_the_schema_refuses_the_file(host, value):
    result = parse(host, 'recipe', recipe(exposure_compensation_thirds=value))
    assert (result['loaded'], result['refused']) == (0, 1)


def test_exposure_compensation_never_reaches_a_setting_write():
    source = (MOD / 'x100t_fx_recipes.c').read_text(encoding='utf8')
    import re
    code = re.sub(r'/\*.*?\*/', '', source, flags=re.S)
    assert '0x262' not in code and '0x263' not in code and 'EXPOSURE' not in code.upper().replace('"EXPOSURE_COMPENSATION_THIRDS"', '')
