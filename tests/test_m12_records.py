# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 12 records: host-crash boundaries, sixteen-film lifecycle, seven-surface icons, effect cost, menu cost.
Replays recorded runs; boots nothing. Lifecycle and icon runs are checkpoint-restored execution (they say so);
crash controls are uninterrupted. Negative controls check that each comparison can fail."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]


def recorded(path):
    path = DEV / path
    if not path.exists():
        pytest.skip(f'{path} has not been produced')
    return path


def life(name):
    return json.loads(recorded(f'reports/m12-life/{name}/life.json').read_text())


def log(name):
    return recorded(f'reports/m12-crash-{name}.log').read_text().splitlines()


# Host crash (X100T_M12_HOST_CRASH_INVESTIGATION.md)

@pytest.mark.parametrize('k', (0, 1, 3, 6))
def test_one_restore_at_any_point_lets_the_shot_survive(k):
    lines = log(f'ra{k}')
    assert lines[0].startswith(f'restored after {k} keys') and lines[-1] == 'survived'


@pytest.mark.parametrize('k', (0, 3))
def test_negative_control_the_capture_without_restore_still_crashes(k):
    lines = log(f'sa{k}')
    assert lines[0].startswith(f'restored=False after {k} keys')
    assert lines[-1].startswith('i=') and lines[-1] != 'survived', 'an uninterrupted run must still crash: the defect is not fixed'


def test_restored_and_crashing_runs_reach_the_same_guest_state():
    survived, crashed = log('ra0'), log('sa0')
    state = lambda lines: lines[1].split('state=')[1]
    assert state(survived) == state(crashed) == '1b5e8aaafe72082e'
    assert survived[-1] == 'survived' and crashed[-1] != 'survived'


# Sixteen-film lifecycle (X100T_M12_SIXTEEN_FILM_LIFECYCLE.md)

def films(name):
    return [(s['step'], s['film']) for s in life(name)['steps']]


def test_lifecycle_runs_declare_checkpoint_restored_execution():
    for name in ('l-save', 'l-boot', 'l-gone', 'l-back', 'l-replaced', 'l-corrupt', 'l-reload', 'l-bad2'):
        report = life(name)
        assert report['execution'] == 'checkpoint-restored every two steps' and report['failure'] is None


def test_all_seven_custom_slots_recall_after_a_cold_boot():
    assert films('l-boot')[:7] == [('recall:1', 24), ('recall:2', 29), ('recall:3', 39), ('recall:4', 0), ('recall:5', 14),
                                   ('recall:6', 39), ('recall:7', 27)]
    sets = [s['film_set'] for s in life('l-boot')['steps'][5:7]]
    assert sets == [39, 27], 'C6 and C7 apply their native recipes'


def test_missing_films_fall_back_and_come_back_with_their_ids():
    gone, back = dict(films('l-gone')), films('l-back')
    assert life('l-gone')['card_valid'] == 0x7fdf
    assert gone['recall:3'] == gone['recall:2'] == 0
    assert back[:3] == [('recall:3', 39), ('recall:2', 29), ('recall:6', 39)]
    assert life('l-back')['card_valid'] == 0xffff


def test_corrupt_film_fails_safe_and_replaced_content_is_used():
    assert life('l-corrupt')['card_valid'] == 0x7fff and films('l-corrupt')[0] == ('recall:3', 0)
    assert life('l-replaced')['card_valid'] == 0xffff and films('l-replaced')[0] == ('recall:3', 39)


def test_duplicates_and_bad_files_are_excluded_deterministically():
    report = life('l-bad2')
    d = report['directory']
    assert (d['claimed'], d['duplicated'], d['candidates'], d['duplicates'], d['ignored']) == (0xffff, 0x8060, 19, 6, 4)
    assert report['card_valid'] == 0x7f81


def test_reloads_keep_the_same_sixteen_names():
    reloads = [s['reload'] for s in life('l-reload')['steps'] if s['step'] == 'reload']
    assert [r['loads'] for r in reloads] == [2, 3, 4, 5, 6]
    assert all(r['directory']['claimed'] == 0xffff and len(set(r['directory']['names'])) == 16 for r in reloads)


def test_every_lifecycle_shot_matches_its_reference():
    compare = json.loads(recorded('reports/m12-life/compare.json').read_text())
    shots = {k: v for k, v in compare.items() if k != 'controls'}
    assert len(shots) == 7 and all(v['pixels'] == 0 for v in shots.values())
    assert compare['l-bad2']['second']['pixels'] == 0


def test_negative_control_different_references_differ():
    controls = json.loads(recorded('reports/m12-life/compare.json').read_text())['controls']
    assert len(controls) == 5 and all(v > 1_000_000 for v in controls.values())


# Icons (X100T_M12_ICON_VISUAL_QUALIFICATION.md)

def test_sixteen_block_icons_are_distinct_on_all_seven_surfaces():
    render = json.loads(recorded('reports/m12-icons/surfaces-blocks/render.json').read_text())
    assert render['style'] == 'blocks' and render['failure'] is None and render['card_valid'] == '0xffff'
    surfaces = json.loads(recorded('reports/m12-icons/surfaces-blocks/surfaces.json').read_text())
    assert len(surfaces) == 7
    for name, row in surfaces.items():
        assert row['distinct'] == 16, name
        assert row['weakest_strong_px'] >= 9, name


def test_q_tile_hard_pairs_differ_by_a_block():
    blocks = json.loads(recorded('reports/m12-icons/q-pairs.json').read_text())['q-blocks']
    assert blocks['minimum strong difference over all pairs'] >= 30
    # A 7 x 7 px block is 49 px: the one-cell pairs differ by exactly that.
    assert all(blocks[pair]['pixels'] == 49 for pair in ('5-6', '8-9', '15-16', '6-8', '9-8'))


# Effect cost (X100T_M12_EFFECT_PERFORMANCE.md)

def passes(name):
    return json.loads(recorded(f'reports/m12-fx/{name}/run.json').read_text())['passes']


def test_table_build_costs_about_five_percent_of_an_effects_pass():
    rows = passes('fx-all')
    cost = [p['end_instructions'] - p['start_instructions'] for p in rows]
    assert cost == [680_000_000, 649_000_000, 648_500_000]
    assert 0.03 < (cost[0] - cost[1]) / cost[1] < 0.06


def test_negative_control_effects_off_does_almost_nothing():
    cost = [p['end_instructions'] - p['start_instructions'] for p in passes('fx-none')]
    assert all(c <= 500_000 for c in cost)


# Menu cost (X100T_M12_SIXTEEN_FILM_RELEASE_GATES.md, gate 18)

def menu(name):
    return {r['key']: r for r in json.loads(recorded(f'reports/m12-menu/{name}.json').read_text())['rows']}


def test_sixteen_films_do_not_load_the_menus_harder_than_four():
    four, sixteen = menu('c4'), menu('c16')
    assert sixteen['FILM39']['film'] == 39 and four['FILM27']['film'] == 27
    for key in ('FILM14', 'FILM24', 'FILM27'):
        assert sixteen[key]['per_second'] < 1.05 * four[key]['per_second'], key


# Sixteen-film default (X100T_M12_DEFAULT_ENABLEMENT.md)

def test_sixteen_card_films_are_the_default():
    import os
    from x100t_dev import film_assets, film_processing_mod
    if 'X100T_FILM_CARDS' in os.environ:
        pytest.skip('a capacity experiment is selected')
    assert film_assets.CARD_COUNT == 16 and film_processing_mod.CARD_DEFINES == ('FILM_CARDS=16',)
    assert film_processing_mod.BUILD.name == 'build'
    assert '#define FILM_CARDS 16' in (DEV / 'mod/x100t_film_processing.h').read_text()


def test_default_adapter_is_the_qualified_sixteen_film_build():
    # M52 correction: the default build now carries four films relative to PROVIA (film_transfer.py). The qualified
    # sixteen-film build is still reproduced byte for byte by build(relative=False), recorded beside it; the default
    # differs from it only in those four films' recipe rows (tests/test_m52_films.py).
    qualified = json.loads(recorded('reports/film-processing/build-m51-reproduction/manifest.json').read_text())
    assert qualified['size'] == 5420
    assert qualified['region_sha256'] == 'f53c8791b66e978528adcc6af143a110e80f22c6b8adbf5f09e10839326f0914'
    manifest = json.loads(recorded('reports/film-processing/build/manifest.json').read_text())
    assert manifest['size'] == 5420
    assert manifest['region_sha256'] == 'bb9dffbcfe9858ceedb6880074ad267a89c8a2456c4bdf72ff99d43215b562a0'


def default_compare():
    return json.loads(recorded('reports/m12-default/compare.json').read_text())


def test_default_reruns_repeat_every_lifecycle_result():
    rows = default_compare()['life']
    assert set(rows) == {'l-save', 'l-boot', 'l-gone', 'l-back', 'l-corrupt', 'l-replaced', 'l-reload', 'l-bad2'}
    assert all(r['failure'] is None and r['steps_equal'] for r in rows.values())
    shots = [s for r in rows.values() for s in r['shots']]
    assert len(shots) == 8 and all(s['pixels'] == 0 for s in shots)
    assert rows['l-boot']['films'][:7] == [24, 29, 39, 0, 14, 39, 27]


def test_default_jpegs_equal_the_qualified_jpegs_byte_for_byte():
    for name, row in default_compare()['effects'].items():
        assert row['identical'] and row['planes_identical'] and row['unlit_identical'], name
        assert row['code_bytes'] == [270016, 270048], name


def test_default_draws_the_seven_surfaces_like_the_qualified_build():
    surfaces = default_compare()['surfaces']
    assert surfaces['panels'] == 128 and surfaces['differing'] == [] and surfaces['card_valid'] == '0xffff'


def test_negative_control_default_comparison_can_fail():
    assert default_compare()['control']['cf-203/cf-provia'] > 1_000_000
