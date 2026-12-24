# SPDX-License-Identifier: GPL-2.0-or-later
"""M86: the recorded emulator results the reports cite, checked as they were recorded. Nothing is booted here."""
import json
from pathlib import Path

import pytest

PROV = Path(__file__).resolve().parents[1] / 'reports/m86-prov'
load = lambda name: json.loads((PROV / name).read_text(encoding='utf-8'))
RATIOS = ('32', '169', '11', '6524', '43', '54', '176', '235', '76')


@pytest.mark.parametrize('ratio', RATIOS)
@pytest.mark.parametrize('build', ['b10', 'b11'])
def test_framing_shows_the_saved_crop_and_changes_no_file(build, ratio):
    row = load('framing/matrix.json')['checks'][f'{build}-{ratio}']
    assert row['files_equal'] and row['playback_equal']
    for display, edge in (('lcd', 2), ('evf', 3)):
        (x, y, w, h), (mx, my, mw, mh) = row['expected_' + display], row[display + '_framing']
        assert 0 <= mx - x <= edge and 0 <= my - y <= edge and 0 <= w - mw <= 2 * edge and 0 <= h - mh <= 2 * edge


@pytest.mark.parametrize('name,photos', [('raw', 1), ('cont', 2), ('fsim', 3), ('ae', 3), ('iso', 3), ('wb', 3), ('dr', 3), ('identical', 3),
                                         ('filmchange', 3), ('rawchange', 3), ('brackets', 6), ('transition', 4)])
def test_a_photo_s_maker_note_names_its_own_development(name, photos):
    row = load('b27/stage.json')[name]
    assert len(row['photos']) == photos
    for index, photo in enumerate(row['photos']):
        assert photo['development'] == index and photo['maker']['stage'] == row['developments'][index]['stage']
        assert row['developments'][index]['tick'] < photo['maker']['tick'] < photo['tick']


def test_the_photo_record_gives_each_bracket_frame_its_own_film():
    rows = load('b27/photo-record.json')
    on, ref = rows['bkt-on'], rows['first-on'] + rows['ref-on'][1:]
    assert len(on) == len(ref) == 3
    assert [r['film_mode'] for r in on] == [r['film_mode'] for r in ref] and len({r['film_mode'] for r in on}) == 3
    assert all(r['against_reference']['differing'] == 0 for r in on)
    # without the record, frames 2 and 3 carry the first film's name in their borders
    assert [r['against_reference']['differing'] > 0 for r in rows['bkt-off']] == [False, True, True]
    raw, same = rows['raw-on'], rows['id-on']
    assert [r['against_reference']['differing'] for r in raw] == [0, 0, 0]
    assert same[0]['against_reference']['differing'] == 0 and {r['film_mode'] for r in same} == {ref[0]['film_mode']}


def test_custom_settings_bracket_equals_single_shots():
    rows = load('bracket/summary.json')
    # photos 1-3 against three single shots, the second bracket against the first, and the shot after leaving the bracket
    # against a camera that never bracketed
    assert (len(rows['set']), len(rows['leave']), len(rows['ref'])) == (6, 4, 3) and len({r['sha256'] for r in rows['set'][:3]}) == 3
    assert len(rows['compare']) == 7 and all(c['maker_equal'] for c in rows['compare'])
    exact = [c for c in rows['compare'] if c['a'] not in ('set 4', 'set 6')]
    assert len(exact) == 5 and [c['differing'] for c in exact] == [0] * 5
    # C1 and C3 hold GRAIN EFFECT, whose seed advances with every photo (x100t_still_effects.c), so the second press repeats
    # their photos with new grain and nothing else: no shift in brightness, and the grain layer's own neighbor correlation
    for name, lowest in (('set 4', 0.5), ('set 6', 0.25)):
        c = next(c for c in rows['compare'] if c['a'] == name)
        assert 0 < c['max'] < 32 and abs(c['signed_mean']) < 0.01 and c['neighbor'] > lowest, name


def test_phone_transfers_are_whole_or_not_counted():
    rows = load('phone/summary.json')
    for name in ('full', 'fits', 'modf-6524', 'modf-ultra', 'modf-stacked', 'modf-fine', 'modf-176', 'modf-recipe'):
        row = rows['m86-ph-' + name]
        assert row['phone']['done'] and [len(f['equals']) for f in row['received'].values()] == [1], name
    assert [len(f['equals']) for f in rows['m86-ph-again']['received'].values()] == [1, 1]       # twice in one session
    assert 'ended the session' in rows['m86-ph-larger']['phone']['error']      # 12,289,000 bytes: CANNOT BE TRANSMITTED
    for name in ('cancel', 'leave', 'larger', 'fine', 'nothing', 'no-phone', 'no-ap'):
        row = rows['m86-ph-' + name]
        assert not row['phone']['done'] and all(not f['equals'] for f in row['received'].values()), name


def test_no_effect_run_leaks_or_exhausts_a_stack():
    runs = load('stack/measure.json')['runs']
    for name in ('every', 'raw', 'bkt', 'stacked', 'short', 'endure', 'ready'):
        row = runs[name]
        assert row['failure'] is None and 496 < row['task27'] <= 1752 and row['balance'][0] is True, name
        assert row['balance'][1]['entered'] == row['photos'] > 0, name
        assert row['lowest_margins'][0][0] >= 344


def test_build_12_reproduces_build_11():
    for job, row in load('build12/compare.json').items():
        assert row['outcome'][0] == row['outcome'][1] == 'completed' and row['error'][0] == row['error'][1] and row['steps_equal'], job
        assert all(p == 'identical' or p['differing'] == 0 for p in row['photos'].values()), job


def test_recipe_slots_survive_recall_edit_and_cold_boot():
    rows = load('recipes/summary.json')
    for n in (2, 4, 5, 6):
        for kind in ('fav', 'edit', 'cold'):
            row = rows[f'm86-rcp-{kind}{n}']
            assert row['exit'] == '0' and row['failure'] is None and row['film_mode'] == '0x200', (kind, n)
            # applied (0), grade 1 (WEAK): the favorite recipe stays in charge of its slot, after a stock save too (M50)
            assert row['vignette_peek'].startswith('0000000001000000'), (kind, n)


def test_conversion_is_the_same_on_the_new_default():
    rows = load('conversion/new-default.json')
    assert set(rows) == {'m86-cv-M-off', 'm86-cv-M-every', 'm86-cv-M-film-12'}
    assert all(r['differing'] == 0 for r in rows.values())


def test_the_interface_keeps_running_during_a_pass():
    runs = load('stack/measure.json')['runs']
    longest = max(runs['ready']['ready']['windows'], key=lambda w: w['ticks'])
    # the mod's pass lies between the primary encode's start and its begin; stock's same interval is under 100 ticks
    assert longest['ticks'] > 10_000_000 and longest['dispatcher_loops'] > 100 and longest['longest_gap'] < 1_200_000
    assert max(w['ticks'] for w in runs['ready-stock']['ready']['windows']) < 1000


def test_the_long_run_uses_no_stack_much_deeper_than_the_short_one():
    runs = load('stack/measure.json')['runs']
    short, long = runs['short']['stacks'], runs['endure']['stacks']
    assert runs['endure']['photos'] == 12 and set(short) == set(long)
    assert {t: long[t] - short[t] for t in short if long[t] != short[t]} == {'9': 8, '44': 48, '80': 36}
