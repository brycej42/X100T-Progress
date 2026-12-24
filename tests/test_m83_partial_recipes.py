# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 B-26 (X100T_M83_PARTIAL_RECIPES.md): FujiMod's tone_effects list, and the semantics of absent, OFF, zero, default,
unsupported and invalid recipe values, through the recipe parser compiled for the host (the native file)."""
import pytest

from test_m79_vignette_native import BASE, counts, values
from test_parser_host import host  # noqa: F401  (fixture)


@pytest.mark.parametrize('text, grade, partial', [
    ('vignette strong, rolloff strong', 3, 1), ('rolloff strong, vignette medium', 2, 1),
    ('vignette weak, rolloff strong, shadows cyan weak, highlights orange strong, balance +1', 1, 1),
    ('vignette weak ,  rolloff strong', 1, 1), ('vignette medium', 2, 0), ('', 0, 0)])
def test_tone_effects_list_applies_vignette_and_marks_other_items_partial(host, text, grade, partial):
    valid, got = values(host, dict(BASE, tone_effects=text))
    assert valid == 1 and got[22] == grade
    c = counts(host, dict(BASE, tone_effects=text))
    assert c['loaded'] == 1 and c['partial'] == partial and c['skipped'] == partial


@pytest.mark.parametrize('text', ['vignette weak, vignette strong', 'vignette weak,', ', rolloff strong', 'vignette weak,,rolloff'])
def test_malformed_tone_lists_refuse_the_recipe(host, text):
    assert values(host, dict(BASE, tone_effects=text))[0] == 0
    assert counts(host, dict(BASE, tone_effects=text))['refused'] == 1


def test_absent_effect_keys_take_the_schema_default_off(host):
    valid, got = values(host, dict(BASE))
    assert valid == 1 and got == [0] * 24


def test_explicit_off_and_zero_equal_the_default_but_are_given(host):
    valid, got = values(host, dict(BASE, tone_effects='', smooth_skin='off', clarity=0))
    assert valid == 1 and got == [0] * 24
    assert counts(host, dict(BASE, tone_effects='', smooth_skin='off', clarity=0))['partial'] == 0


@pytest.mark.parametrize('body', [dict(tone_effects='vignette weak', smooth_skin='weak'),
                                  dict(tone_effects='vignette strong, rolloff weak', smooth_skin='strong')])
def test_vignette_and_smooth_skin_are_independent_fields(host, body):
    valid, got = values(host, dict(BASE, **body))
    assert valid == 1 and got[22] == {'vignette weak': 1, 'vignette strong, rolloff weak': 3}[body['tone_effects']]
    assert got[23] == {'weak': 1, 'strong': 2}[body['smooth_skin']]


@pytest.mark.parametrize('body', [dict(smooth_skin='medium'), dict(clarity=6), dict(tone_effects=1)])
def test_invalid_values_refuse_the_recipe(host, body):
    assert values(host, dict(BASE, **body))[0] == 0
