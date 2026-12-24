# SPDX-License-Identifier: GPL-2.0-or-later
"""M47 host tier: halation SIZE and ULTRA, CLARITY, C1-C7 recall, RESET and recipe compatibility
(X100T_M47_ADVANCED_EFFECTS.md, X100T_M47_IMAGE_QUALITY.md). Source contracts and recorded-run evidence in
reports/m47-prov; no emulator run, no camera."""
import json
import math
import re
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import custom_run, fx_menu, recipe_editor  # noqa: E402

P = DEV / 'reports/m47-prov'


def load(name):
    return json.loads((P / name).read_text())


RESULTS, HALO, CLARITY = load('results.json'), load('halation.json'), load('clarity.json')


# ---------------- storage contract ----------------
def test_new_keys_extend_the_file_without_moving_old_ones():
    header = (DEV / 'mod/x100t_fx_settings.h').read_text()
    body = re.search(r'enum fx_setting \{(.*?)FX_EFFECT_COUNT', header, re.S).group(1)
    order = re.sub(r'/\*.*?\*/', '', body, flags=re.S).split(',')      # M55 correction: comments are not keys
    names = [n.strip() for n in order if n.strip()]
    # M55 correction: LIGHT LEAKS appends three keys after these eight, which keep their order and limits.
    assert names[:8] == ['FX_GRAIN_ROUGHNESS', 'FX_GRAIN_SIZE', 'FX_HALATION_STRENGTH', 'FX_HALATION_COLOR',
                         'FX_CHROME_EFFECT', 'FX_CHROME_BLUE', 'FX_HALATION_SIZE', 'FX_CLARITY']
    assert names[8:11] == ['FX_LEAKS', 'FX_LEAKS_COLOR', 'FX_LEAKS_EXPIRED']
    assert names[11:13] == ['FX_BORDERS', 'FX_BORDERS_STYLE']      # M56 correction: FILM BORDERS appends two more
    assert names[13:17] == ['FX_STAMP', 'FX_STAMP_STYLE', 'FX_STAMP_FORMAT', 'FX_STAMP_CORNER']   # M57 correction: DATE STAMP four
    # M79 correction (2026-12-15): VIGNETTE appends value 22 after the half-step tone values; nothing earlier moves.
    # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): SMOOTH SKIN appends value 23 after VIGNETTE; nothing earlier moves.
    assert names[17:] == ['FX_NEGATIVE', 'FX_MONO_WC', 'FX_MONO_MG', 'FX_TONE_HL', 'FX_TONE_SH', 'FX_VIGNETTE', 'FX_SMOOTH_SKIN']      # M58 correction: NEGATIVE appends one; M64: MONOCHROMATIC COLOR two; M72 correction (2026-12-08): half-step HIGHLIGHT / SHADOW TONE two
    assert '#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3}' in (DEV / 'mod/x100t_fx_settings.h').read_text()   # M82 correction (2026-12-16): + SMOOTH SKIN (three levels); M79 correction (2026-12-15): + VIGNETTE; M57 correction: one table, in the header; M58 correction: + NEGATIVE; M64: + MONOCHROMATIC COLOR; M72 (2026-12-08): + half-step tone


def test_recipe_parser_knows_the_new_keys():
    source = (DEV / 'mod/x100t_fx_recipes.c').read_text()
    assert '{"Ultra", 4}' in source and '{"halation_size", spreads, FX_HALATION_SIZE}' in source
    assert 'candidate->values[FX_CLARITY] = (unsigned char)(number >= 0 ? number : 5 - number);' in source
    assert '_Static_assert(sizeof(struct fx_recipe) == 54' in source       # M79 correction (2026-12-15): + VIGNETTE's one, padded; M72 correction (2026-12-08): + half-step tone's two; M64 correction: + MONOCHROMATIC COLOR's two; M55-M57 corrections: 38 + LIGHT LEAKS' three + FILM BORDERS' two + DATE STAMP's four, padded


def test_halation_engine_sources_are_not_edited_for_size_or_ultra():
    source = (DEV / 'mod/x100t_still_effects.c').read_text()
    assert 'static const unsigned int scale[HALO_SPREADS] = {5, 7, 9};' in source
    assert 'settings->gain = (settings->gain * 25 + 8) / 16;' in source
    for path in ('adapted/x100t/halation/setting.c', 'adapted/taylor/halation/setting.c'):
        assert 'ULTRA' not in (DEV / path).read_text().upper().replace('X70_HALO_ULTRA', '')


@pytest.mark.parametrize('radius, spread, expected', [(5, 0, 5), (7, 0, 7), (9, 0, 9), (5, 1, 7), (7, 1, 10), (9, 1, 13),
                                                       (5, 2, 9), (7, 2, 13), (9, 2, 16)])
def test_spread_radii_stay_in_the_engine_bound(radius, spread, expected):
    value = (radius * (5, 7, 9)[spread] + 2) // 5
    assert min(value, 16) == expected and 1 <= expected <= 16


@pytest.mark.parametrize('strong, ultra', [(256, 400), (128, 200), (304, 475)])
def test_ultra_gain_continues_the_progression_within_the_engine_bound(strong, ultra):
    assert (strong * 25 + 8) // 16 == ultra <= 1024


# ---------------- menus ----------------
def test_halation_page_is_strength_color_size():
    (_, _, items), = fx_menu.PAGES
    halation = dict((row[1], row[2]) for row in items[1][1])
    assert list(halation) == ['STRENGTH', 'COLOR', 'SIZE']
    assert halation['STRENGTH'] == ('OFF', 'WEAK', 'MEDIUM', 'STRONG', 'ULTRA')
    assert halation['SIZE'] == ('REALISTIC', 'MEDIUM', 'LARGE')


def test_clarity_row_lists_the_manual_values_in_order():
    (_, _, items), = fx_menu.PAGES
    clarity, = [item for item in items if item[1] == 'CLARITY']       # M55 correction: LIGHT LEAKS now follows it
    assert items.index(clarity) == custom_run.CLARITY_ROW
    assert [label for _, label in clarity[2]] == ['+5', '+4', '+3', '+2', '+1', '0', '-1', '-2', '-3', '-4', '-5']
    assert dict(clarity[2]) == {5: '+5', 4: '+4', 3: '+3', 2: '+2', 1: '+1', 0: '0', 6: '-1', 7: '-2', 8: '-3', 9: '-4', 10: '-5'}
    assert custom_run.CLARITY_ROWS == {key: row for row, (key, _) in enumerate(clarity[2])}


def test_every_value_label_is_measured():
    extents = json.loads(fx_menu.VALUE_EXTENTS.read_text())
    labels = {label for _, _, items in fx_menu.PAGES for item in items
              for row in (item[1] if isinstance(item[1], tuple) else (item,)) if not isinstance(row, str)
              for label in ([v if isinstance(v, str) else v[1] for v in row[2]])}
    assert not extents['unmeasured'] and labels <= set(extents['right_edges'])


@pytest.mark.parametrize('label', ['ULTRA', 'REALISTIC', '0', '+5', '-5', '+1'])
def test_new_value_shifts_land_on_the_stock_edge(label):
    extents = json.loads(fx_menu.VALUE_EXTENTS.read_text())
    units = fx_menu.value_shift(label)
    # Whole layout units move a value by floor(9u/8) px, so some shifts land 1 px off (REALISTIC: -36 for -37).
    assert abs(math.floor(units * fx_menu.LAYOUT_TO_SCREEN) + extents['right_edges'][label] - extents['stock_value_edge']) <= 1


def test_rendered_new_values_end_within_three_pixels_of_stock():
    alignment = load('alignment.json')
    assert all(abs(v['right'] - alignment['stock_edge']) <= 3 for v in alignment['values'])


# ---------------- recipes ----------------
def test_editor_accepts_the_new_parameters_and_keeps_old_recipes():
    new = recipe_editor.Recipe(name='n', effects={'halation_strength': 'Ultra', 'halation_size': 'Large', 'clarity': -3}).to_json()
    assert new['halation_size'] == 'Large' and new['clarity'] == -3
    old = recipe_editor.Recipe(name='o', effects={'halation_strength': 'Medium'}).to_json()
    assert 'halation_size' not in old and 'clarity' not in old


@pytest.mark.parametrize('effects', [{'clarity': 6}, {'clarity': True}, {'clarity': '+2'}, {'halation_size': 'Huge'},
                                     {'halation_strength': 'Extreme'}])
def test_editor_refuses_out_of_range_values(effects):
    with pytest.raises(recipe_editor.RecipeError):
        recipe_editor.Recipe(name='x', effects=effects).validate()


def test_host_editor_recipes_recall_in_the_emulator():
    final = RESULTS['final']
    new, old = final['m47-final-recipe-c1'], final['m47-final-recipe-c2']
    assert new['film'] == 3 and new['live'][:7] == [1, 0, 4, 0, 0, 0, 2] and new['clarity']['amount'] == -3
    assert old['film'] == 1 and old['live'][:7] == [0, 0, 2, 1, 2, 0, 0] and old['clarity']['amount'] == 0


# ---------------- halation SIZE and ULTRA ----------------
def test_realistic_and_off_reproduce_m45_exactly():
    assert RESULTS['identity'] == dict(chart_off_vs_m45=0, realistic_vs_m45_strong_warm=0, clarity0_vs_chart_off=0)


def test_sizes_spread_farther_in_order_without_brightening():
    r, m, l = (HALO[n] for n in ('strong-warm-realistic', 'strong-warm-medium', 'strong-warm-large'))
    assert r['radius_dark']['5'] < m['radius_dark']['5'] < l['radius_dark']['5']
    assert r['profile_dark']['20'] > m['profile_dark']['20'] > l['profile_dark']['20']      # the near field falls
    assert r['profile_dark']['240'] < m['profile_dark']['240'] < l['profile_dark']['240']   # the far field rises
    assert {n: HALO[n]['run']['lease_used'] for n in ('strong-warm-realistic', 'strong-warm-large')} == \
           {'strong-warm-realistic': 503168, 'strong-warm-large': 503168}


def test_ultra_is_stronger_than_strong_without_new_clipping():
    s, u = HALO['strong-warm-realistic'], HALO['ultra-warm-realistic']
    assert u['ring_4_40_dark_r60'] > s['ring_4_40_dark_r60'] and u['profile_dark']['20'] > s['profile_dark']['20']
    assert u['new_clipped'] == 0 and HALO['ultra-warm-large']['new_clipped'] == 0


def test_large_and_clarity_at_all_nine_sizes_and_raw_untouched():
    sizes = load('sizes.json')
    large = [v for k, v in sizes.items() if k.startswith('m47-large-size')]
    clarity = [v for k, v in sizes.items() if k.startswith('m47-clarity-size')]
    assert len(large) == 9 and all(v['vs_large'] < 3 < 15 < v['vs_off'] for v in large)
    assert len(clarity) == 9 and all(v['clarity'] == dict(amount=3, result=1, bytes=377088) and v['vs_no_clarity'] > 1.5 for v in clarity)
    raw = load('raw.json')
    assert set(raw) == {'L-3x2 large', 'L-3x2 clarity', 'S-1x1 large', 'S-1x1 clarity'}
    assert all(row['cfa_data_identical'] and row['jpeg_mean_abs_diff'] > 1 and row['preview_mean_abs_diff'] > 1 for row in raw.values())


# ---------------- clarity ----------------
def test_clarity_changes_broad_structure_not_fine_detail_or_color():
    for name, direction in (('plus2', 1), ('plus5', 1), ('minus3', -1), ('minus5', -1)):
        r = CLARITY[name]
        ratios = r['grating_amplitude_ratio']
        assert all(abs(ratios[p] - 1) <= 0.01 for p in ('2', '4', '8', '16', '32'))
        assert (ratios['64'] - 1) * direction > 0.1
        assert r['chroma_max_abs_change'] == 0 and r['hard_edge_black_side'] == 0 and r['hard_edge_white_side'] == 0
        assert set(r['new_black_from']) <= {'1', '20'} and set(r['new_white_from']) <= {'253', '254'}
    assert CLARITY['plus5']['grating_amplitude_ratio']['64'] > CLARITY['plus2']['grating_amplitude_ratio']['64']


def test_clarity_zero_is_the_baseline_and_memory_stays_within_the_peak():
    assert CLARITY['0']['identical_to_off']
    every = CLARITY['all_effects']
    assert every['clarity']['bytes'] == 377088 < every['lease_used'] == 503168


# ---------------- recall, persistence, reset ----------------
def test_c1_to_c7_recall_restores_film_and_effects():
    recall = RESULTS['recall']
    for k, expected in recall['expected'].items():
        got = recall['recalled'][k]
        assert got['failure'] is None and got['film'] == expected['film'] and got['live'][:7] == expected['values']


def test_persistence_and_cold_boot():
    final = RESULTS['final']
    a, b = final['m47-final-persist-a'], final['m47-final-persist-b']
    assert a['live'][:7] == b['live'][:7] == final['expected'][:7] and b['clarity']['amount'] == a['clarity']['amount'] == -2
    assert b['saves'] == 0 and b['load_status'] == 0 and final['cold_boot_shot_vs_first'] == 0
    assert final['m47-final-slot']['live'][:7] == final['expected'][:7] and final['m47-final-slot']['clarity']['amount'] == -2


def test_shooting_menu_reset_leaves_film_effects_alone():
    reset = RESULTS['reset']
    assert reset['film'] == 0 and reset['before_film'] == 1           # stock settings reset (ASTIA -> PROVIA)
    assert reset['live'][:7] == [1, 1, 1, 0, 0, 1, 1] and reset['saves'] == 0
