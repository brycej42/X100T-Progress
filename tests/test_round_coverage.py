# SPDX-License-Identifier: GPL-2.0-or-later
"""Face race, cold-boot ACROS, memory evidence, English crash and audit records."""
import json

import numpy as np
from PIL import Image
import pytest

from x100t_dev import acros_recipes, film_processing_compare as compare, hook_verify

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
FINAL = BASE / 'film-final'
RACE = json.loads((BASE / 'race/summary.json').read_text())
PHASES = ('0.03', '0.07', '0.13', '0.19')


def saved(name):
    return RACE[name]['frames']


def test_acros_cold_boot_restores_every_film_word():
    report = json.loads((FINAL / 'boot-20/start.json').read_text())
    words = compare.words(report['words'])
    expected = compare.predicted(acros_recipes.recipes()[0])
    assert len(expected) == 30 and all(words[key] == value for key, value in expected.items())


def test_acros_cold_boot_renders_the_same_pixels():
    after = np.asarray(Image.open(FINAL / 'boot-20/DSCF0001.JPG').convert('RGB'))
    before = np.asarray(Image.open(FINAL / 'mono-jp/DSCF0001.JPG').convert('RGB'))
    assert np.array_equal(after, before)


def test_race_happens_without_the_adapter():
    assert [saved(f'none-{phase}') for phase in PHASES] == [0, 1, 0, 1]
    assert [saved(f'none-{phase}-800000') for phase in PHASES] == [1, 1, 0, 1]


@pytest.mark.parametrize('phase', PHASES)
def test_derived_latency_passes_every_phase_tried(phase):
    assert saved(f'none-{phase}-1200000') == 1
    assert saved(f'none-{phase}-2400000') == 1
    assert saved(f'adapter-{phase}-2400000') == 1


def test_operating_latency_keeps_its_margin():
    from x100t_dev.film_bracket_run import FACE_RESULT_TICKS
    assert int(FACE_RESULT_TICKS) >= 2 * 1_200_000


@pytest.mark.parametrize('language', ['jp', 'en'])
def test_sentinel_keeps_the_candidate_and_catches_zero_writes(language):
    report = json.loads((BASE / f'boot/sentinel-{language}/sentinel.json').read_text())
    assert 'Not proof of safety' in report['limits'] and report['filled_at_instruction'] == 0
    rows = {row['range'][0]: row for row in report['stages'][-1]['rows']}
    assert rows['0x4d0000']['changed_words'] == 0
    assert rows['0x4c4000']['changed_words'] == 12288
    assert rows['0x63000']['changed_words'] > 0


def test_language_changes_memory_use():
    def written(language):
        return json.loads((BASE / f'boot/census-{language}/census.json').read_text())['outside_loaded_written']
    assert ['0x6e0000', '0x7c0000', 896] in written('jp')
    assert ['0x6e0000', '0x720000', 256] in written('en')


def test_heap_break_stays_below_the_limit():
    for language in ('jp', 'en'):
        breaks = json.loads((BASE / f'boot/census-{language}/census.json').read_text())['heap_breaks']
        assert all(0xdd2b00 <= int(value, 16) < 0xf52b00 for value in breaks)


def test_guard_range_closes_at_the_arena_end():
    rows = json.loads((BASE / 'boot/guard1/guard.json').read_text())
    assert ['0x1cc0000', '0x280000'] in [row['guard'][:2] for row in rows]
    assert rows[-1]['guard'][:2] == ['0x1f40000', '0x0']
    assert rows[-1]['vectors'][3:5] == ['0x8a073c', '0x8a07f0']


def test_english_crash_controls_are_recorded():
    logs = dict(line.split() for line in (BASE / 'crash/exit.log').read_text().splitlines())
    assert logs == {'en-menu': '0', 'jp-both': '0', 'en-both': '139', 'en-shots': '0'}
    extra = dict(line.split() for line in (BASE / 'crash/exit2.log').read_text().splitlines())
    assert extra['ye'] == extra['mono'] == extra['red'] == '0' and extra['en-nocap'] == '139'


def test_crash_is_deterministic_without_screenshots():
    last = [(BASE / f'crash/{name}/steps.log').read_text().splitlines()[-1] for name in ('en-both', 'en-nocap')]
    assert last[0] == last[1]


def test_pr120_comparison_is_recorded():
    rows = json.loads((BASE / 'acros/upstream-acros.json').read_text())['rows']['N']
    assert rows['ours']['q1'] < rows['stock']['q1'] < rows['upstream-acros']['q1']
    assert rows['upstream-acros']['sky_green_skin_red'][1] > rows['ours']['sky_green_skin_red'][1] + 10


def test_grain_comparison_keeps_host_label():
    text = (hook_verify.ROOT / '.tools/x100t-dev/X100T_GRAIN_RESEARCH.md').read_text(encoding='utf8')
    assert '3. Emulated ARM execution | **Not done**' in text


def test_color_chrome_study_leaves_neutrals_and_chroma():
    base = np.array(json.loads((BASE / 'color-chrome/base/run.json').read_text())['patches'])
    run = json.loads((BASE / 'color-chrome/fxb/run.json').read_text())
    change = np.array(run['patches']) - base
    assert run['chroma_changed'] == 0
    assert np.abs(change[6]).max() == 0 and np.abs(change[7]).max() == 0
    assert change[2].min() < -30


def test_jpeg_seam_matches_uniquely():
    rows = json.loads((BASE / 'hook-match.json').read_text())
    for name in ('metadata_begin_compression', 'metadata_submit_compression', 'metadata_start_compression'):
        assert len(rows[name]['matches']) == 1
    assert rows['ui_apply_setting']['matches'] == []


def test_stock_q_tile_follows_the_provisional_dial():
    rows = json.loads((BASE / 'qfn/dial1/run.json').read_text())['rows']
    assert [row['fsim'] for row in rows] == [10, 9, 23, 9]


def test_q_selection_reaches_a_photo():
    report = json.loads((BASE / 'qfn/dial2/run.json').read_text())
    assert report['failure'] is None and report['selected']['fsim'] == 14
    assert report['photo']['film_mode'][2] == '00f1'
    assert report['photo']['patches'][0] == [54.63, 23.63, 28.63]


def test_chinese_partial_run_recorded_the_model_gap():
    report = json.loads((BASE / 'boot/sentinel-zh2/sentinel.json').read_text())
    assert '0xfff79830' in report['failure'] and 'copy control 0x2' in report['failure']


def test_chinese_session_completes_with_the_tile_upload_model():
    report = json.loads((BASE / 'boot/sentinel-zh3/sentinel.json').read_text())
    assert 'failure' not in report or report['failure'] is None
    rows = {row['range'][0]: row for row in report['stages'][-1]['rows']}
    assert rows['0x4d0000']['changed_words'] == 0 and rows['0x7c0000']['changed_words'] == 0


def test_chinese_uses_the_upper_font_range_as_japanese_does():
    written = json.loads((BASE / 'boot/census-zh3/census.json').read_text())['outside_loaded_written']
    assert ['0x6e0000', '0x7c0000', 896] in written


def test_only_chinese_issues_the_upload_in_this_session():
    def controls(language):
        return (BASE / f'boot/gfx/{language}/watch.txt').read_text().count('address=4294416416, width=4, operation=<BusOperation.WRITE: \'write\'>, value=2,')
    assert [controls(name) for name in ('zh', 'en', 'jp')] == [1, 0, 0]


def test_stock_tile_routine_is_top_down_morton_with_words_unchanged():
    rows = json.loads((BASE / 'boot/gfx/tile1/proof.json').read_text())['rows']
    plain = [row for row in rows if not row['flip'] and not row['convert']]
    assert len(plain) == 4 and all(row['ran'] and row['top_down_equal'] and row['same_words'] for row in plain)
    assert [row for row in rows if row['flip']][0]['bottom_up_equal']
    assert not [row for row in rows if row['convert']][0]['top_down_equal']


def test_arm_pass_reaches_the_encoder_only_at_its_rectangle():
    marked = json.loads((BASE / 'jpeg/pass1/run.json').read_text())
    control = json.loads((BASE / 'jpeg/pass0/run.json').read_text())
    assert marked['runs'] == 1 and marked['inside_mean'] == [255.0, 255.0, 255.0]
    assert control['runs'] == 0 and control['inside_mean'] != [255.0, 255.0, 255.0]
    assert marked['outside_mean'] == control['outside_mean']


@pytest.mark.parametrize('arm,host', [('arm-fxb', 'fxb'), ('arm-cc', 'cc')])
def test_arm_color_chrome_matches_the_host_jpeg_byte_for_byte(arm, host):
    ran = json.loads((BASE / f'color-chrome/{arm}/run.json').read_text())
    reference = json.loads((BASE / f'color-chrome/{host}/run.json').read_text())
    assert ran['failure'] is None and ran['ran'] == 1 and ran['prepare'] == 0 and ran['plane'] == '0x46a0e7c0'
    assert ran['sha256'] == reference['sha256'] and ran['bytes'] == reference['bytes']


def test_primary_begin_precedes_the_encoder_and_the_plane_holds():
    report = json.loads((BASE / 'jpeg/seam4/run.json').read_text())
    begin = [row for row in report['events'] if row['name'] == 'begin' and row['kind'] == 1][0]
    assert begin['packet']['source_address'] == 0x46a0e7c0 and begin['packet']['source_half_stride'] == 0x1350
    last = [row for row in report['encoder'] if row['a'] == '0xfff62100' and row['v'] == '0x46a0e7c0'][0]
    assert begin['ticks'] < last['t'] and report['plane_after_shot'] == [begin['plane_at_begin']]


def test_primary_keeps_stock_output_bounds():
    report = json.loads((BASE / 'jpeg/seam4/run.json').read_text())
    channel = [row for row in report['events'] if row['name'] == 'begin' and row['kind'] == 1][0]['channel']
    assert int(channel[4], 16) == 11_985_408 and int(channel[5], 16) == 10_786_867


@pytest.mark.parametrize('language', ['jp', 'en', 'zh'])
def test_candidates_stay_unwritten_through_the_extended_session(language):
    report = json.loads((BASE / f'boot/ext/{language}/sentinel.json').read_text())
    assert 'Not proof of safety' in report['limits'] and report['failure'] is None
    assert [stage['stage'] for stage in report['stages']] == ['boot', 'photo', 'playback', 'menus', 'bracket', 'auto power-off']
    assert report['halt']['kind'] in ('supply-off', 'stock-halt')
    assert all(stage['rows'][0]['changed_words'] == stage['rows'][1]['changed_words'] == 0 for stage in report['stages'])


@pytest.mark.parametrize('language', ['jp', 'en', 'zh'])
def test_mmio_watch_did_not_overflow(language):
    report = json.loads((BASE / f'boot/ext2/{language}/sentinel.json').read_text())
    assert 'watch_error' not in report and report['mmio_watch_full'] is False and report['mmio_rows'] > 5_000_000


def test_no_abort_from_rec_through_shots():
    report = json.loads((BASE / 'boot/guard-hits1/run.json').read_text())
    assert report['failure'] is None and report['total'] == 0 and report['live_words'] == report['handler_words']
    assert report['stages'][-1][0] == 'bracket'


def test_no_safe_region_is_declared():
    for name in ('X100T_MEMORY_SAFETY.md', 'X100T_PHYSICAL_TEST_READINESS.md', 'X100T_JPEG_SEAM.md'):
        assert 'NO SAFE REGION VERIFIED' in (hook_verify.ROOT / '.tools/x100t-dev' / name).read_text(encoding='utf8')


def test_one_guard_abort_before_rec_and_none_after():
    report = json.loads((BASE / 'boot/guard-hits2/run.json').read_text())
    assert report['failure'] is None and report['total'] == 1 and report['installed_at'] == 300_000
    assert report['rows'] == [dict(kind='prefetch', lr='0x1cf4fac', address='0x1cf4fa8', spsr='0x53')]
    assert all(stage[2] == 1 for stage in report['stages'])


def test_traditional_chinese_rules_out_the_second_candidate():
    report = json.loads((BASE / 'boot/lang/ext-b/sentinel.json').read_text())
    first, second = report['stages'][0]['rows'][:2]
    assert first['changed_words'] == 0
    assert second['changed_words'] == 131072 and second['first'] == '0x7c0000' and second['last'] == '0x83fffc'
    census = json.loads((BASE / 'boot/lang/census-b/census.json').read_text())
    assert ['0x6e0000', '0x8a0000', 1792] in census['outside_loaded_written']


@pytest.mark.parametrize('name', ['a', 'c'])
def test_korean_and_arabic_leave_both_ranges(name):
    report = json.loads((BASE / f'boot/lang/ext-{name}/sentinel.json').read_text())
    assert report['failure'] is None
    assert all(stage['rows'][0]['changed_words'] == stage['rows'][1]['changed_words'] == 0 for stage in report['stages'])


def test_first_candidate_stays_unwritten_in_thirteen_languages():
    names = ['a', 'b', 'c', 'u5', 'u6', 'u7', 'u8', 'u9', 'u10', 'u11']
    paths = [f'boot/ext/{name}/sentinel.json' for name in ('jp', 'en', 'zh')] + [f'boot/lang/ext-{name}/sentinel.json' for name in names]
    for path in paths:
        report = json.loads((BASE / path).read_text())
        assert all(stage['rows'][0]['changed_words'] == 0 for stage in report['stages'])


@pytest.mark.parametrize('name', ['u5', 'u6', 'u7', 'u8', 'u9', 'u10', 'u11'])
def test_remaining_languages_leave_both_ranges(name):
    report = json.loads((BASE / f'boot/lang/ext-{name}/sentinel.json').read_text())
    assert report['failure'] is None and all(stage['rows'][1]['changed_words'] == 0 for stage in report['stages'])
