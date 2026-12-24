# SPDX-License-Identifier: GPL-2.0-or-later
"""C1-C7 effect settings and two-file storage: real runs by native keys, compared by decoded pixels."""
import json

import pytest

from x100t_dev import custom_run, hook_verify, still_effects, stock_image

DEV = hook_verify.ROOT / '.tools/x100t-dev'
F = DEV / 'reports/custom-run'
OLD, NEW = [1, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 1]
CUTS = (0, 100_000, 300_000, 500_000, 600_000, 700_000, 800_000, 1_000_000, 2_000_000, 5_000_000)


def run(name):
    return json.loads((F / name / 'run.json').read_text())


@pytest.fixture(scope='module')
def compare():
    return json.loads((F / 'compare.json').read_text())


def test_every_hook_site_is_stock():
    image = stock_image.load('x100t-111')
    assert image.u32(still_effects.PROFILE_COPY) == still_effects.PROFILE_COPY_WORD
    for _, _, address, word in still_effects.PROFILE_OBSERVERS:
        assert image.u32(address) == word


def test_stock_copy_carries_the_film_setting():
    text = (DEV / 'mod/x100t_fx_profiles.c').read_text()
    assert '0x193' in text


def test_record_is_one_sector_with_room_for_recipes():
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    # M57 correction: format 3 holds 32 values per set (X100T_M57_SETTINGS_V2.md); still one 512-byte sector with a reserve.
    # M66 correction (2026-12-06): SETTING CONTROL's policies word takes the first 4 of the 60 reserved bytes
    # (X100T_M66_RECIPE_SETTING_CONTROL.md); the record is still one 512-byte sector.
    # M75 correction (2026-12-10): IMAGE SIZE's added-ratio word takes the next 4 reserved bytes (was reserved[56], now
    # aspect + reserved[52]; X100T_M75_CROP_ARCHITECTURE.md); the record is still one 512-byte sector.
    # M87 correction (2026-12-23): the shooting options and FILM ROLL's record take 40 of those 52 bytes
    # (X100T_M87_CUSTOM_SETTINGS_BKT.md); the record is still one 512-byte sector.
    assert 'char recipe[16]' in header and 'FX_FILE_VALUES = 32' in header and 'reserved[60]' not in header
    assert 'reserved[56]' not in header
    assert (header.index('struct fx_set sets[FX_SET_COUNT];') < header.index('unsigned int policies;') <
            header.index('unsigned int aspect;') < header.index('unsigned char options[FX_OPTION_COUNT];') <
            header.index('unsigned char roll[24];') < header.index('unsigned char reserved[12];') < header.index('unsigned int checksum;'))
    assert '#define FX_OPTION_COUNT 16' in header and 'reserved[52]' not in header
    assert 8 * 4 + 8 * (4 + 32 + 16) + 4 + 4 + 16 + 24 + 12 + 4 == 512


def test_save_never_uses_rename_or_delete():
    source = (DEV / 'mod/x100t_fx_settings.c').read_text()
    assert 'rename' not in source.split('#include')[1].lower() and 'storage_delete' not in source


@pytest.mark.parametrize('slot', custom_run.SLOTS)
def test_build_stores_each_slot_across_cold_boots(slot):
    report = run(f'build{slot}')
    store = report['store']
    assert report['failure'] is None and report['halt']['kind'] in ('supply-off', 'stock-halt')
    assert store['save_status'] == 0 and store['verify_fails'] == 0
    assert tuple(store['sets'][slot - 1]['values']) == custom_run.SLOTS[slot][1] and store['sets'][slot - 1]['present'] == 1


def test_files_alternate_across_cold_boots():
    assert [run(f'build{slot}')['store']['source'] for slot in range(2, 8)] == [0, 1, 0, 1, 1, 0]


@pytest.mark.parametrize('slot', custom_run.SLOTS)
def test_recall_gives_the_film_and_effects_of_the_slot(slot):
    report = run(f'final{slot}')
    film, values = custom_run.SLOTS[slot]
    assert tuple(report['store']['values']) == values and report['shots'][0]['modes']['fsim'] == film


@pytest.mark.parametrize('slot', custom_run.SLOTS)
def test_recalled_jpeg_equals_setting_it_directly(compare, slot):
    assert compare[f'final{slot}_vs_reference'] == 0


@pytest.mark.parametrize('key', ['round_trip_first_vs_plain', 'round_trip_last_vs_plain', 'round_trip_c2_vs_first_frame_c2', 'quick_vs_slot2', 'fn_vs_slot3',
                                 'select_cancel_vs_no_recall', 'edit_cancel_vs_no_recall', 'recover_vs_no_recall', 'damaged_both_vs_other_card'])
def test_paths_equal_their_reference(compare, key):
    assert compare[key] == 0


def test_round_trip_really_changed_the_image(compare):
    assert compare['round_trip_c2_vs_c1'] > 0 and compare['new_vs_old'] > 0


def test_red_on_acros_is_a_slot():
    assert custom_run.SLOTS[2] == (20, (0, 0, 3, 1, 0, 0)) and run('final2')['state']['halo_used_color'] == 2


def test_all_effects_off_slot():
    assert custom_run.SLOTS[5][1] == (0,) * 6 and run('final5')['state']['runs'] == 1


def test_previews_do_not_reach_the_card():
    for name in ('select-cancel', 'edit-cancel'):
        store = run(name)['store']
        assert store['saves'] == 0 and store['generation'] == 30


def test_effects_only_save_stores_and_recalls():
    store = json.loads((DEV / 'reports/custom/h2/run.json').read_text())['store']
    assert store['sets'][0]['values'] == [1, 0, 0, 0, 0, 0] == store['values'] and store['counts'][6] == 1


@pytest.mark.parametrize('name', ['h3', 'h4'])
def test_dialog_cancel_and_back_keep_the_slot(name):
    store = json.loads((DEV / f'reports/custom/{name}/run.json').read_text())['store']
    assert store['sets'][0]['values'] == [2, 1, 0, 0, 0, 0] and store['counts'][6] == 0


def test_raw_jpeg_from_a_slot():
    report = run('raw-b')
    assert report['store']['values'] == [2, 1, 0, 0, 0, 0] and report['state']['runs'] == 1 and report['state']['repeats'] == 1
    assert (F / 'raw-b/DSCF0001.RAF').exists()


def test_bracket_from_a_slot():
    report = run('bracket')
    assert report['store']['values'] == [2, 1, 0, 0, 0, 0] and report['state']['runs'] == 3 and len(report['photos']) == 3


def test_newest_file_damaged_recovers_the_previous_generation():
    store = run('recover-newest')['store']
    assert store['load_status'] == 0 and store['generation'] == 29 and store['values'] == OLD


def test_both_files_damaged_gives_stock_effects():
    store = run('damaged-both')['store']
    assert store['load_status'] == 0xffffffff and store['values'] == [0] * 6


def test_other_card_recalls_stock_film_with_effects_off():
    report = run('other-card')
    assert report['store']['load_status'] == 6 and report['store']['values'] == [0] * 6 and report['shots'][0]['modes']['fsim'] == 3


def test_missing_card_fails_safely():
    report = run('no-card')
    assert report['failure'] is None and report['store']['load_status'] == 2 and report['store']['save_status'] == 2


def test_full_card_still_saves_over_the_pair():
    store = run('full-pair')['store']
    assert store['save_status'] == 0 and store['generation'] == 31 and store['verify_fails'] == 0


def test_version_1_file_upgrades_and_reloads():
    first, second = run('v1-file')['store'], run('v1-boot')['store']
    assert first['source'] == 0 and first['generation'] == 1 and first['target'] == 0
    assert second['source'] == 1 and second['values'] == [1, 0, 0, 1, 0, 0]


@pytest.mark.parametrize('cut', CUTS)
def test_power_cut_keeps_complete_settings(cut):
    store = run(f'boot-cut{cut}')['store']
    assert store['load_status'] == 0
    assert (store['generation'], store['values']) in ((30, OLD), (31, NEW))


def test_some_cuts_landed_before_and_after_the_commit():
    states = {run(f'cut{cut}')['cut']['state'] for cut in CUTS}
    assert states == {0, 2}


@pytest.mark.parametrize('cut', (0, 100_000, 300_000, 500_000))
def test_early_cut_image_is_the_old_settings(compare, cut):
    assert compare[f'cut{cut}_old_vs_no_recall'] == 0


@pytest.mark.parametrize('cut', (600_000, 700_000, 800_000, 1_000_000, 2_000_000))
def test_late_cut_image_is_the_new_settings(compare, cut):
    assert compare[f'cut{cut}_new_vs_complete'] == 0


@pytest.mark.parametrize('name', ['final1', 'fn3', 'quick', 'nested-all', 'film-q'])
def test_hooks_stay_in_place(name):
    report = run(name)
    assert report['failure'] is None and report['hooks'] and all(report['hooks'].values())


def test_nested_menus_keep_their_bytes():
    assert run('nested-all')['photos'][-1]['bytes'] == 3810074
