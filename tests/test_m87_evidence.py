# SPDX-License-Identifier: GPL-2.0-or-later
"""M87: the recorded emulator results the reports cite, checked as they were recorded. Nothing is booted here."""
import json
from pathlib import Path

import pytest

PROV = Path(__file__).resolve().parents[1] / 'reports/m87-prov'
load = lambda name: json.loads((PROV / name).read_text(encoding='utf-8'))
ADDED = ('6524', '43', '54', '176', '235', '76')


@pytest.mark.parametrize('photo', [f'all {i}' for i in range(1, 10)] + [f'back {i}' for i in range(1, 8)] + ['raw 1'] +
                         [f'kept {i}' for i in range(1, 4)] + [f'missing {i}' for i in range(1, 7)])
def test_custom_settings_bracket_equals_single_shots(photo):
    row = next(r for r in load('bracket/summary.json')['compare'] if r['a'] == photo)
    assert row['max'] == 0 and row['maker'] and row['exposure'] and row['exif']


def test_bracket_thumbnails_belong_to_their_own_photo():
    seen = load('bracket/summary.json')['thumbnails']
    # slots C1 C2 C3 / C4 C5 C6 / C7 C7 C1: only the repeated slots share a picture
    assert seen['all'] == [[0, 8], [1], [2], [3], [4], [5], [6, 7], [6, 7], [0, 8]] and seen['kept'] == [[0], [1], [2]]


def test_bracket_with_raw_and_with_a_full_card_does_what_stock_does():
    rows = load('bracket/summary.json')
    assert (len(rows['raw']['jpeg']), len(rows['raw']['raf'])) == (1, 1)      # stock offers no bracket with RAW: one photo, live settings
    assert all(rows[k]['failure'] is None and not rows[k]['jpeg'] for k in ('full', 'fullstock'))


@pytest.mark.parametrize('ratio', ADDED)
def test_framing_styles_change_the_screen_only_outside_the_picture(ratio):
    row = load('framing/matrix.json')[ratio]
    assert row['same_files'] and row['same_playback']
    styles = set(row['against_off'])
    assert 'line' in styles and ({'black', 'semi'} <= styles or ratio not in ('6524', '43'))
    for style, screens in row['against_off'].items():
        for screen, changed in screens.items():
            assert changed['inside'] == 0 and changed['outside'] > 0, (style, screen)


@pytest.mark.parametrize('ratio', ('32', '169', '11', *ADDED))
@pytest.mark.parametrize('size', 'lms')
def test_reduced_phone_copies_keep_the_whole_picture(size, ratio):
    row, = load('phone/summary.json')[f'm87-ph-after-{size}{ratio}']['received'].values()
    assert abs(row['error']) < 0.005 and row['psnr']['whole'] > 29 and row['thumbnail'] == [160, 120] and row['exif'] == row['size']
    if 'cut43' in row['psnr']:                                      # nearer the whole picture than its 4:3 part, which B-29 sent
        assert row['psnr']['whole'] > row['psnr']['cut43'] + 3


@pytest.mark.parametrize('ratio', ('54', '176', '235', '6524', '76'))
def test_the_fault_is_in_m86s_image(ratio):
    row, = load('phone/summary.json')[f'm87-ph-before-l{ratio}']['received'].values()
    assert row['size'] == [2048, 1536] and row['psnr']['cut43'] > row['psnr']['whole'] + 10


def test_original_phone_files_are_identical_and_the_final_image_agrees():
    rows = load('phone/summary.json')
    for name in ('l235', 'l76', 'm6524', 's54'):
        assert [f['identical'] for f in rows[f'm87-ph-full-{name}']['received'].values()] == [True], name
    for name in ('l6524', 'l235', 'm76', 'l32'):
        final, = rows[f'm87-ph-final-{name}']['received'].values()
        first, = rows[f'm87-ph-after-{name}']['received'].values()
        assert (final['size'], final['psnr']) == (first['size'], first['psnr']), name
    assert not any(f.get('size') for f in rows['m87-ph-cancel-6524']['received'].values())          # a canceled transfer is not a photo


def test_vignette_applies_in_a_conversion_and_nothing_else_changes():
    pairs = load('conversion/summary.json')['pairs']
    for same in ('before-strong / M86 default off', 'off / M86 default off', 'chrome / M86 chrome', 'then-shot / shot'):
        assert pairs[same]['max'] == 0, same
    corners = [pairs[f'{grade} / off']['rings'][-1] for grade in ('weak', 'medium', 'strong')]
    assert 1 > corners[0] > corners[1] > corners[2] > 0.7
    for title in ('strong / off', 'chrome-strong / chrome', 'acros-strong / acros-off'):
        rings = pairs[title]['rings']
        assert rings == sorted(rings, reverse=True) and rings[-1] < 0.8, title


def test_every_photo_names_its_own_film_after_a_film_change():
    rows = load('record/summary.json')
    films = {f['file']: f['maker']['0x1401'] for f in rows['burst']['files']}
    assert films == {f'DSCF000{n}.{k}': '06f1' if n < 3 else '01f1' for n in range(1, 5) for k in ('JPG', 'RAF')}
    assert all(c['max'] == 0 for c in rows['compare']) and len(rows['compare']) >= 3


def test_optimized_and_ordinary_builds_give_the_same_photos():
    rows = load('compiler/summary.json')
    # A / B: M86's switches, C / D: M87's. Equal: the photos, the pass counters, the task 27 stack and no failure
    assert all(rows[f'{pair} {kind}'] is True for pair in ('AB', 'CD') for kind in ('every', 'skin', 'wide'))


@pytest.mark.parametrize('name,size', [('photo-oz', 311529), ('all-oz', 317456)])
def test_the_optimized_image_crosses_code_states_correctly(name, size):
    d = load(f'compiler/interworking-{name}.json')
    assert (d['image_bytes'], len(d['defects']), len(d['function_word_defects']), d['m83_defects']) == (size, 0, 0, 0)
    assert d['thumb_functions'] > 200 and len(d['crossing_edges'] if isinstance(d['crossing_edges'], list) else range(d['crossing_edges'])) > 50


def test_framing_lines_leave_the_stacks_where_stock_leaves_them():
    rows = load('stack/measure.json')['build12']
    assert rows['line-stock']['lowest_margins'] == rows['line-off']['lowest_margins'] == rows['line-dark']['lowest_margins'] == rows['line-bright']['lowest_margins']
    assert all(r['error'] is None and r['lowest_margins'][0][0] >= 344 for r in rows.values())


def test_the_interface_keeps_running_during_a_pass():
    runs = load('stack/measure.json')['runs']
    longest = max(runs['ready']['ready']['windows'], key=lambda w: w['ticks'])
    assert longest['ticks'] > 10_000_000 and longest['dispatcher_loops'] > 100 and longest['longest_gap'] < 1_200_000
    assert max(w['ticks'] for w in runs['ready-stock']['ready']['windows']) < 1000


@pytest.mark.parametrize('name,photos', [('roll12', 12), ('roll24', 24), ('roll36', 36), ('two36', 72), ('mix100', 100)])
def test_long_sessions_finish_and_return_every_lease(name, photos):
    row = load('roll/measure.json')['runs'][name]
    assert row['failure'] is None and row['photos'] >= photos and row['balance'][0] is True
    count = row['balance'][1]
    assert count['entered'] == count['exited'] == row['photos'] == count['lease_acquires'] == count['lease_releases'] and count['lease_skips'] == 0
    assert row['lowest_margins'][0][0] >= 344 and 496 < row['task27'] <= 1800


@pytest.mark.parametrize('name,photos', [('roll12', 13), ('roll24', 25), ('roll36', 37), ('two36', 72), ('mix100', 100)])
def test_every_photo_of_the_long_sessions_opens_and_names_its_film(name, photos):
    row = load('roll/files.json')[name]
    assert row['photos'] == row['decoded'] == row['different'] == photos and row['complete'] and row['exif_equal'] and row['wrong_film'] == []


def test_the_mixed_session_ends_as_clean_as_a_new_camera():
    row, run = load('roll/files.json')['features'], load('roll/measure.json')['runs']['features']
    assert row['photos'] == row['decoded'] == row['different'] == 36 and row['raws'] == 1 and row['film_tags'] == 20
    assert row['complete'] and row['exif_equal'] and row['last_equals_reference']
    assert run['failure'] is None and run['balance'][0] is True and run['lowest_margins'][0][0] >= 344


def test_a_bracket_counts_one_frame_and_an_exposure_bracket_three():
    row = load('roll/measure.json')['runs']['count']
    assert (row['shots'], row['photos'], row['rafs'], row['options'][11]) == (7, 17, 1, 11)      # 1+1+1+1+1+3+3 exposures
