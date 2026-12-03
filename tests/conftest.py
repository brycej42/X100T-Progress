# SPDX-License-Identifier: GPL-2.0-or-later
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

# M40: select and verify the approved FujiMod emulator (complete SHA-256) before any test module is imported. A failure
# here stops the whole session: no test may run on another emulator (x100t_dev/emulator_identity.py).
from x100t_dev import emulator_identity as _emulator_identity  # noqa: E402

EMULATOR = _emulator_identity.select()


def pytest_report_header(config):
    return 'emulator: %s sha256 %s (%d bytes)' % (EMULATOR['path'], EMULATOR['sha256'], EMULATOR['size'])


@pytest.fixture(scope='session', autouse=True)
def emulator_identity_held():
    """The emulator loaded in this process is still the verified file when the session ends."""
    yield
    import fujimod._native as native
    assert Path(native.__file__).resolve() == Path(EMULATOR['path']), 'fujimod._native changed during the session'


@pytest.fixture(scope='session')
def x100t():
    from x100t_dev import stock_image
    return stock_image.load('x100t-111')


@pytest.fixture(scope='session')
def x70():
    from x100t_dev import stock_image
    return stock_image.load('x70-110')


# Modules whose fixtures boot the emulator. A smoke run skips them with -m "not boots"; qualification runs everything.
BOOTING_MODULES = {'test_real_rec', 'test_leads_and_emulator', 'test_card_and_sweep', 'test_capture'}
# Modules that read recorded emulator runs and boot nothing.
REPLAY_MODULES = {'test_recipe_groups', 'test_iso_recipe', 'test_auto_iso', 'test_custom_settings', 'test_native_menus', 'test_nested_menus', 'test_film_display_recipes',
                  'test_film_menu', 'test_memory_lease', 'test_round_coverage', 'test_film_bracket', 'test_cache_and_halation', 'test_acros_boot', 'test_grain_arm',
                  'test_playback', 'test_power_cycle', 'test_film_processing', 'test_grain', 'test_film_ui', 'test_bracket',
                  'test_board_checkpoint', 'test_recipe_transactions', 'test_card_film_library', 'test_m11_records', 'test_m12_records', 'test_m26_recipe_recall', 'test_m27_recipe_regression', 'test_m28_hide_films', 'test_m29_hide_builtin', 'test_m30_features', 'test_m31_scenarios', 'test_m32_scenarios', 'test_m33_scenarios', 'test_m34_scenarios', 'test_m35_scenarios', 'test_m36_scenarios', 'test_m37_scenarios', 'test_m38_scenarios', 'test_m39_scenarios', 'test_m40_scenarios'}

# Modules that compile and run code on the host only: no emulator, no recorded run.
HOST_MODULES = {'test_parser_host', 'test_card_discovery', 'test_board_checkpoint_host', 'test_m13_boot_static', 'test_m14_controls', 'test_m15_controls', 'test_m16_controls', 'test_m17_controls', 'test_m18_controls', 'test_m19_controls', 'test_m20_oracle', 'test_m20_census', 'test_m20_controls', 'test_m21_effect_census', 'test_m21_tracker', 'test_m22_effect_records', 'test_m22_tracker', 'test_m23_crosscheck', 'test_m24_dataflow', 'test_m25_analysis', 'test_m25_recipe_editor', 'test_m26_analysis', 'test_m27_menu_abi', 'test_m27_witness_independent', 'test_m28_gates', 'test_m29_gates', 'test_m30_gates', 'test_m31_gates', 'test_m31_features', 'test_m32_gates', 'test_m32_features', 'test_m33_features', 'test_m34_gates', 'test_m34_features', 'test_m35_gates', 'test_m36_gates', 'test_m37_gates', 'test_m38_gates', 'test_m39_gates', 'test_m39_recipe_library', 'test_m40_emulator_identity', 'test_m40_recipe_browser', 'test_m40_host_grain', 'test_m40_gates', 'test_m41_fact_package', 'test_m42_native_and_film', 'test_m43_grain_and_sizes', 'test_m44_effects', 'test_m45_reliability', 'test_m46_menu_architecture', 'test_m47_effects', 'test_m48_clarity_host', 'test_m48_settings', 'test_m49_library', 'test_m50_recipes', 'test_m51_memory', 'test_m52_films', 'test_m53_recipes', 'test_m54_leaks', 'test_m55_leaks', 'test_m56_borders', 'test_m57_settings', 'test_m57_stamp'}

def pytest_collection_modifyitems(items):
    for item in items:
        module = item.module.__name__.rsplit('.', 1)[-1]
        if module in BOOTING_MODULES:
            item.add_marker(pytest.mark.boots)
        elif module in REPLAY_MODULES:
            item.add_marker(pytest.mark.replay)
        elif module in HOST_MODULES:
            item.add_marker(pytest.mark.host)
