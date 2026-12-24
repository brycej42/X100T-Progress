# SPDX-License-Identifier: GPL-2.0-or-later
"""M79 native VIGNETTE (X100T_M79_NATIVE_VIGNETTE.md): effect value 22 on CREATIVE EFFECTS, carried by C1-C7 and recipes
(FujiMod's tone_effects text). Host evidence: the recipe parser compiled for the host, the menu tables and the settings
layout. The native runs are reports/m79_tools/vignette_runs.py."""
import json
import subprocess

import pytest

from test_parser_host import WORK as PARSER_WORK, host  # noqa: F401  (fixture)
from x100t_dev import fx_menu

BASE = dict(v=1, name='V', film_simulation='Provia')


def values(exe, body):
    path = PARSER_WORK / 'vignette.jsn'
    path.write_text(json.dumps(body))
    done = subprocess.run([str(exe), 'values', 'recipe', str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    out = list(map(int, done.stdout.split()))
    return out[0], out[1:]


def counts(exe, body):
    path = PARSER_WORK / 'vignette-case.jsn'
    path.write_text(json.dumps(body))
    done = subprocess.run([str(exe), 'case', 'recipe', str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]
    return dict(zip(('assigned', 'loaded', 'refused', 'skipped', 'films', 'films_refused', 'partial'), map(int, done.stdout.split())))


@pytest.mark.parametrize('text, grade', [('', 0), ('vignette weak', 1), ('vignette medium', 2), ('vignette strong', 3)])
def test_tone_effects_vignette_texts_load_as_value_22(host, text, grade):
    valid, got = values(host, dict(BASE, tone_effects=text))
    assert valid == 1 and len(got) == 24 and got[22] == grade and got[:22] == [0] * 22 and got[23] == 0     # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): + SMOOTH SKIN (value 23), OFF unless its own key is given


# M83 correction (2026-12-16, X100T_M83_PARTIAL_RECIPES.md, B-26): tone_effects is read as FujiMod's comma-separated
# list, so "vignette weak, rolloff strong" applies VIGNETTE WEAK (1) and stays partial for rolloff; the others are unchanged.
@pytest.mark.parametrize('text, grade', [('vignette weak, rolloff strong', 1), ('rolloff strong', 0), ('Vignette Medium', 0),
                                         ('vignette', 0), ('vignette extra', 0)])
def test_other_tone_texts_are_skipped_and_mark_the_recipe_partial(host, text, grade):
    valid, got = values(host, dict(BASE, tone_effects=text))
    assert valid == 1 and got[22] == grade              # the recipe loads; VIGNETTE is its list item, else OFF
    c = counts(host, dict(BASE, tone_effects=text))
    assert c['loaded'] == 1 and c['partial'] == 1


@pytest.mark.parametrize('value', [2, None, True, ['vignette weak'], 'v' * 97])
def test_tone_effects_must_be_short_text(host, value):
    assert values(host, dict(BASE, tone_effects=value))[0] == 0


def test_menu_row_and_setting_slot():
    assert fx_menu.VIGNETTE_ROW == (22, 'VIGNETTE', ('OFF', 'WEAK', 'MEDIUM', 'STRONG'))
    assert fx_menu.CREATIVE[2][-2] == fx_menu.VIGNETTE_ROW     # M82 correction (2026-12-16): SMOOTH SKIN EFFECT's row (23) follows it
    assert fx_menu.CREATIVE[2][-1] == fx_menu.SKIN_ROW
    assert fx_menu.setting_of(22) == 0x412 and 0x412 not in fx_menu.SETTING_IDS
    assert len(fx_menu.PAGES) == len(set(map(id, fx_menu.PAGES)))
