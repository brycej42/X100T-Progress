# SPDX-License-Identifier: GPL-2.0-or-later
"""M55 host tier: native LIGHT LEAKS (X100T_M55_NATIVE_LIGHT_LEAKS.md, X100T_M55_CREATIVE_SETTINGS.md): recipe keys through the
card parser compiled for the host with sanitizers, the settings and menu definitions, the memory blocks, and the
recorded M55 evidence in reports/m55-prov. No emulator run, no camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_parser_host import host, parse  # noqa: E402,F401  (the sanitized parser harness and its fixture)
from x100t_dev import fx_menu, memory_layout as ml, recipe_editor  # noqa: E402

P = DEV / 'reports/m55-prov'
EVIDENCE = json.loads((P / 'm55.json').read_text())
BASE = dict(v=1, name='L', film_simulation='Provia')


def recipe(**fields):
    return dict(BASE, **fields)


# ---------------- recipes ----------------
@pytest.mark.parametrize('fields', [dict(light_leaks=a, light_leaks_color=b, light_leaks_expired=c)
                                    for a in ('off', 'subtle', 'strong') for b in ('warm', 'red', 'rainbow') for c in ('off', 'on')])
def test_every_light_leaks_combination_loads_whole(host, fields):
    result = parse(host, 'recipe', recipe(**fields))
    assert (result['loaded'], result['partial'], result['refused']) == (1, 0, 0)


@pytest.mark.parametrize('fields', [dict(light_leaks='Strong'), dict(light_leaks='blinding'), dict(light_leaks=2),
                                    dict(light_leaks_color='Warm'), dict(light_leaks_color='blue'), dict(light_leaks_expired=True),
                                    dict(light_leaks_expired='yes'), dict(light_leaks_expired='On')])
def test_invalid_light_leaks_values_refuse_the_whole_recipe(host, fields):
    assert parse(host, 'recipe', recipe(**fields))['refused'] == 1      # nothing is partly applied


def test_older_recipes_without_the_keys_still_load(host):
    assert parse(host, 'recipe', recipe(grain_roughness='Strong', clarity=2))['loaded'] == 1


def test_host_editor_knows_fujimods_enums():
    assert recipe_editor.EFFECTS['light_leaks'] == ('off', 'subtle', 'strong')
    assert recipe_editor.EFFECTS['light_leaks_color'] == ('warm', 'red', 'rainbow')
    assert recipe_editor.EFFECTS['light_leaks_expired'] == ('off', 'on')


# ---------------- settings and menu ----------------
def test_setting_ids_and_page():
    assert [fx_menu.setting_of(i) for i in (0, 7, 8, 9, 10)] == [0x3e0, 0x3e7, 0x3f8, 0x3f9, 0x3fa]
    page = dict((item[0], item[1]) for item in fx_menu.PAGES[0][2] if not isinstance(item[0], int))
    assert page['LIGHT LEAKS'] == ((8, 'LEAKS', ('OFF', 'SUBTLE', 'STRONG')), (9, 'COLOR', ('WARM', 'RED', 'RAINBOW')),
                                   (10, 'EXPIRED', ('OFF', 'ON')))
    # M56 correction: two more pages follow (CREATIVE EFFECTS, FILM BORDERS); LIGHT LEAKS keeps its group and setting.
    assert fx_menu.PAGE_GROUPS[:4] == (0x2e, 0x2f, 0x29, 0x28) and fx_menu.PAGE_SETTINGS[3] == 0x3f3
    assert len(fx_menu.PAGES[0][2]) + len(fx_menu.PAGE_ACTIONS['FILM EFFECTS']) == 7      # a stock page's seven rows
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    # M57 correction: one setting table replaces the range constants; LIGHT LEAKS keeps 0x3f8-0x3fa.
    assert 'FX_LEAKS, FX_LEAKS_COLOR, FX_LEAKS_EXPIRED' in header and 'P, P, P, P, P, P, P, P, FX_LEAKS, FX_LEAKS_COLOR, FX_LEAKS_EXPIRED,' in (DEV / 'mod/x100t_fx_settings.c').read_text()
    # M58 correction: NEGATIVE adds an eighteenth limit (2).
    assert '#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3}' in (DEV / 'mod/x100t_fx_settings.h').read_text()   # M82 correction (2026-12-16): + SMOOTH SKIN (three levels); M79 correction (2026-12-15): + VIGNETTE; M72 correction (2026-12-08): + half-step tone
    assert (DEV / 'mod/x100t_still_entry.S').read_text().count('    SLOT r') == 4


def test_value_edges_measured():
    extents = json.loads((DEV / 'src/x100t_dev/fx_value_extents.json').read_text())
    assert extents['unmeasured'] == [] and {'SUBTLE', 'RAINBOW', 'ON'} <= set(extents['right_edges'])


def test_state_blocks_grew_in_place():
    blocks = {b[2].split(' ')[0]: (b[0], b[1]) for b in ml.STATE_BLOCKS}
    # M56 correction: the C1-C7 recipe array grew again (7 x 44 bytes); the values block is M55's.
    # M57 correction: values moved to +0x2c00 (32 words) and recipes grew to 7 x 48 in place.
    assert blocks['x100t_fx_values'] == (0x2c00, 0x80) and blocks['x100t_fx_recipes'] == (0x2400, 0x170)     # M64 correction: 7 x 50; M72 correction (2026-12-08): 7 x 52 in 0x170
    # M58 correction: x100t_fx_quality follows (+0x2ca0, 0x20). M87 correction: then the shooting options (+0x2cc0, 0x40).
    assert ml.check_state_blocks() == 0x2d00


# ---------------- recorded evidence ----------------
@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


def test_feature_inventory():
    old = json.loads((DEV / 'reports/m54-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['milestone'] == 'M55' and new['total'] == 65
    changed = {r['name']: r['status'] for r in new['features']}
    before = {r['name']: r['status'] for r in old['features']}
    assert {k for k in changed if changed[k] != before[k]} == {'LIGHT LEAKS (incl. EXPIRED)'}
    assert changed['LIGHT LEAKS (incl. EXPIRED)'] == 'EMULATOR VERIFIED'
