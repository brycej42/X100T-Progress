# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock leases, RED halation, burst skip, seeds, tone words and NR limits."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pytest

from x100t_dev import cache_model, hook_verify, halation_scenes, still_effects

DEV = hook_verify.ROOT / '.tools/x100t-dev'
R = DEV / 'reports'
L = R / 'lease/run'
RED = R / 'halation/red'
F = R / 'final'


def load(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return load(path)['photos'][0]['sha256']


def test_every_lease_routine_has_one_x100t_match():
    rows = load(R / 'lease-match.json')
    for name in ('record_object_group', 'record_canonical_object_group', 'record_append_group_object_record', 'record_resolve_object_code', 'dispatch_wait_reserved_timed',
                 'dispatch_enter_nested_critical', 'dispatch_leave_nested_critical'):
        assert len(rows[name]['matches']) == 1


def test_lease_uses_the_matched_addresses():
    rows = load(R / 'lease-match.json')
    assert still_effects.STOCK['record_object_group'] == int(rows['record_object_group']['matches'][0], 16)
    assert still_effects.STOCK['dispatch_wait_reserved_timed'] == int(rows['dispatch_wait_reserved_timed']['matches'][0], 16)
    assert hex(still_effects.STOCK['dispatch_signal_reserved_wait']) in rows['dispatch_signal_reserved_wait']['matches']


def test_group_has_room_during_the_pass():
    row = next(g for g in load(R / 'lease/survey1/survey.json')['during_pass']['groups'] if g['index'] == '0x22')
    assert row['free'] == 85 and row['largest'] == 2466592


def test_idle_registry_is_empty_so_records_alone_prove_nothing():
    assert load(R / 'lease/survey1/survey.json')['rec']['records'] == 0


def test_leased_slots_stay_untouched_by_stock():
    report = load(R / 'lease/sentinel1/run.json')
    final = report['stages'][-1]['changed']
    assert set(final) == {'23', '80', '85'} and '0' not in final and '1' not in final


def test_lease_keeps_the_image():
    assert sha(L / 'warm/run.json') == sha(R / 'halation/strong/run.json')
    assert sha(L / 'all/run.json') == sha(R / 'halation/all/run.json')


def test_lease_values():
    state = load(L / 'warm/run.json')['state']
    assert hex(state['lease_address']) == '0x12857120' and state['lease_bytes'] == 2466592
    assert state['lease_acquires'] == state['lease_releases'] == 1


def test_no_slot_skips_only_halation():
    report = load(L / 'none/run.json')
    assert report['state']['lease_status'] == 1 and report['state']['lease_skips'] == 1 and report['state']['halo_lit'] == 0
    assert sha(L / 'none/run.json') == sha(L / 'grainonly/run.json')


def test_stale_lease_is_not_written_and_is_released():
    state = load(L / 'stale/run.json')['state']
    assert state['lease_check'] == 0xfffffffb and state['lease_skips'] == 1 and state['lease_releases'] == 1
    assert sha(L / 'stale/run.json') == sha(R / 'halation/lamps-off/run.json')


def test_concurrent_leases_do_not_overlap():
    state = load(L / 'concurrent/run.json')['state']
    first, second = state['hold_address'], state['lease_address']
    assert first != second and first + state['hold_bytes'] <= second
    assert sha(L / 'concurrent/run.json') == sha(L / 'warm/run.json')


def test_repeated_captures_balance():
    state = load(L / 'repeat/run.json')['state']
    assert state['lease_acquires'] == state['lease_releases'] == 3


@pytest.mark.parametrize('name', ['all', 'eterna', 'cneg', 'acros', 'velvia', 'mono', 'bracket', 'rawjpeg', 'halt'])
def test_stock_ownership_returns(name):
    report = load(RED / name / 'run.json')
    assert report['failure'] is None and report['state']['lease_acquires'] == report['state']['lease_releases'] > 0
    assert set(report['group_after']) == {'0'} and report['records_after'] == 0


def test_lease_survives_to_power_off():
    assert load(RED / 'halt/run.json')['halt']['kind'] in ('supply-off', 'stock-halt')


@pytest.mark.parametrize('film,value', [('eterna', 14), ('cneg', 15), ('velvia', 1)])
def test_film_adapter_and_halation_coexist(film, value):
    report = load(RED / film / 'run.json')
    assert report['film']['fsim'] == value and report['state']['halo_lit'] > 0 and report['state']['halo_used_color'] == 2


@pytest.mark.parametrize('name', ['weak', 'medium', 'strong', 'scene-point_lights', 'scene-clipped_window', 'scene-headlights', 'scene-neon', 'scene-skin_near_light', 'scene-white_wall', 'scene-dark_only', 'scene-night'])
def test_red_equals_the_oracle(name):
    row = load(RED / 'compare.json')[name]
    assert row['differs_from_oracle'] == 0 and row['padding_changed'] == 0 and row['warm'] == 2 and row['red_radius'] == 9


def test_red_with_grain_composes_exactly():
    assert load(RED / 'compare.json')['grain_then_red']['differs_from_oracle'] == 0


@pytest.mark.parametrize('scene', ['scene-white_wall', 'scene-dark_only'])
def test_red_leaves_scenes_without_sources(scene):
    assert load(RED / 'compare.json')[scene]['changed_bytes'] == 0


def test_recorded_forced_neutral_runs_stay_black_and_white():
    """These runs predate the RED override; test_native_menus.py covers the current rule."""
    row = load(RED / 'compare.json')['acros_red']
    assert row['used_color'] == 1 and row['chroma_min'] == row['chroma_max'] == 128
    assert load(RED / 'mono/run.json')['state']['halo_used_color'] == 1


def test_red_is_redder_and_reaches_further_than_warm():
    rows = load(R / 'halation/scenes-host.json')['headlights']
    warm, red = rows['warm']['rgb_change_by_distance'], rows['red']['rgb_change_by_distance']
    assert red['80'][0] / red['80'][1] > warm['80'][0] / warm['80'][1]
    assert red['280'][0] > 0 and warm['280'][0] == 0
    neutral = rows['neutral']['rgb_change_by_distance']['80']
    assert neutral[0] == neutral[1] == neutral[2]


def test_warm_and_neutral_engine_values_are_unchanged():
    assert halation_scenes.COLORS['warm']['gain'] == (96, 160, 256) and halation_scenes.COLORS['neutral']['gain'] == (48, 80, 128)
    taylor = (DEV / 'adapted/taylor/halation/setting.c').read_text()
    assert '{0, 96, 160, 256}' in taylor and '{0, 48, 80, 128}' in taylor and 'RED' not in taylor.replace('red_', '')


def test_all_effects_off_is_stock():
    assert sha(RED / 'off-all/run.json') == sha(R / 'grain-arm/control/run.json') == sha(F / 'off/run.json')


def test_final_build_keeps_earlier_images():
    assert sha(F / 'strong/run.json') == sha(R / 'grain-arm/strong-small/run.json')
    assert sha(F / 'fxb/run.json').startswith('3265c53e')
    assert sha(F / 'rawjpeg/run.json') == sha(R / 'halation/rawjpeg/run.json')
    assert sha(F / 'all/run.json') == sha(RED / 'all/run.json')


def test_retry_runs_the_pass_once():
    report = load(F / 'retry/run.json')
    assert report['state']['runs'] == 1 and report['shots'][0]['encode']['index'] == 3


def test_burst_frames_skip_effects_and_match_stock():
    report = load(F / 'burst/run.json')
    assert report['continuous_word'] == 1 and report['state']['continuous_skips'] == 1 and report['state']['runs'] == 0
    assert sha(F / 'burst/run.json') == sha(F / 'burst-control/run.json')


def test_continuous_flag_is_not_x70s_offset():
    still = bytes.fromhex(load(R / 'grain-arm/drive/still/run.json')['ui_settings'])
    burst = bytes.fromhex(load(R / 'grain-arm/drive/cl/run.json')['ui_settings'])
    assert still[0x0c] == 0 and burst[0x0c] == 1 and still[0x10] == burst[0x10]


def test_runtime_seed_changes_between_shots():
    report = load(RED / 'seed/run.json')
    assert report['state']['runs'] == 3 and len({photo['sha256'] for photo in report['photos']}) == 3
    assert report['state']['last_seed'] != report['state']['seed']


def pixels(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.int16)


def test_tone_override_equals_stock():
    row = load(R / 'tone/compare.json')
    assert row['override_vs_stock_h1'] == 0 and row['none_vs_base'] == 0 and row['h1_vs_base'] > 0


def test_half_step_lies_between_stock_steps():
    low, middle, high = load(R / 'tone/compare.json')['bright_mean']
    assert low < middle < high


def test_stock_tone_registers():
    nr = load(R / 'nr/compare.json')
    assert all(0xfff44108 <= int(key, 16) <= 0xfff4411c for key in nr['sh-p2']['diff'])
    assert all(0xfff44120 <= int(key, 16) <= 0xfff44130 for key in nr['hi-m2']['diff'])


def test_stock_nr_registers():
    diff = load(R / 'nr/compare.json')['nr-m2']['diff']
    assert set(diff) == {'0xfff44010', '0xfff44014'} and diff['0xfff44010'] == [['0x960096'], ['0x0']]


@pytest.mark.parametrize('name', ['nr-m2', 'nr-p2'])
def test_emulator_does_not_model_nr_pixels(name):
    assert np.array_equal(pixels(R / 'nr/base/DSCF0001.JPG'), pixels(R / f'nr/{name}/DSCF0001.JPG'))


def test_shared_view_rule_covers_leased_memory():
    assert cache_model.scenario(cache_model.STRATEGIES['whole_cache']) is None
    assert cache_model.scenario(cache_model.STRATEGIES['mixed_views_unsafe']) is not None


def test_pass_code_stays_off_rejected_memory():
    assert not 0x7c0000 <= still_effects.CODE < 0x840000 and not 0x7c0000 <= still_effects.STATE < 0x840000


def test_lease_is_never_described_as_code_memory():
    text = (DEV / 'X100T_MEMORY_LEASE.md').read_text(encoding='utf8')
    assert 'says nothing about where code can live' in text and 'NO SAFE REGION VERIFIED' in text
