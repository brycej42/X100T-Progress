# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track C (X100T_M82_SMOOTH_SKIN.md): SMOOTH SKIN EFFECT as a native setting. Host and source evidence: value 23
in format 3 with no new record, setting 0x413 on both sides (C slot table and the Python menu model), the CREATIVE
EFFECTS row, FujiMod's recipe key, and the still pass's level source and RAW CONVERSION refusal."""
import re

from x100t_dev import fx_menu, still_effects as S

MOD = S.DEV / 'mod'


def test_value_23_fits_format_3():
    header = (MOD / 'x100t_fx_settings.h').read_text()
    order = re.search(r'enum fx_setting \{(.*?)FX_EFFECT_COUNT,', header, re.S).group(1)
    names = re.findall(r'\b(FX_[A-Z_]+)\b', re.sub(r'/\*.*?\*/', '', order, flags=re.S))
    assert names.index('FX_SMOOTH_SKIN') == 23 and names[-1] == 'FX_SMOOTH_SKIN'
    limits = re.search(r'#define FX_LIMITS \{([^}]*)\}', header).group(1).split(',')
    assert len(limits) == 24 and limits[23].strip() == '3'
    assert 'FX_FILE_VALUES = 32' in header and '#define FX_POLICY_FIRST 24u' in header   # no record change


def test_setting_ids_agree():
    source = (MOD / 'x100t_fx_settings.c').read_text()
    # M87 correction (2026-12-23): M87's setting IDs follow from 0x414, so the row ends at SMOOTH SKIN
    assert re.search(r'P, A, FX_VIGNETTE, FX_SMOOTH_SKIN, +/\* 0x410-0x413 \*/', source)
    assert 'S, FX_SMOOTH_SKIN, FX_VIGNETTE, FX_MONO_WC, FX_MONO_MG,' in source  # capacity build: 0x45c
    assert fx_menu.setting_of(23) == (0x45c if fx_menu.DIAGNOSTIC_CAPACITY else 0x413)


def test_creative_effects_row():
    rows = fx_menu.CREATIVE[2]
    assert rows[-1] == (23, 'SMOOTH SKIN EFFECT', ('OFF', 'WEAK', 'STRONG'))
    assert rows[-2][1] == 'VIGNETTE' and len(rows) == 7                       # last: no earlier row moved


def test_recipe_key_is_fujimods():
    source = (MOD / 'x100t_fx_recipes.c').read_text()
    assert 'static const struct choice skin_levels[] = { {"off", 0}, {"weak", 1}, {"strong", 2}, {0, 0} };' in source
    assert '{"smooth_skin", skin_levels, FX_SMOOTH_SKIN}' in source
    assert '"SMOOTH SKIN"};' in source and '#define COMPARE_ITEMS 22' in source


def test_pass_reads_the_setting_and_never_smooths_a_conversion():
    source = (MOD / 'x100t_still_effects.c').read_text()
    level = source[source.index('static unsigned int skin_level(void)'):source.index('static void smooth_skin(')]
    assert 'return x100t_fx_values[FX_SMOOTH_SKIN];' in level and '#ifdef X100T_SMOOTH_SKIN_LEVEL' in level
    body = source[source.index('static void smooth_skin('):]
    body = body[:body.index('\n}\n')]
    assert body.index('x100t_fx_skin[0] = 6;') < body.index('if (pass_converting)') < body.index('lease_usable()')
    assert 'pass_converting = converting;' in source
    assert '(skin_level() && !converting)' in source                          # no lease taken for it in a conversion


def test_engine_is_linked_by_default():
    assert "SKIN / 'smooth_skin.c', SKIN / 'smooth_skin_row.S'):" in (S.DEV / 'src/x100t_dev/still_effects.py').read_text()
