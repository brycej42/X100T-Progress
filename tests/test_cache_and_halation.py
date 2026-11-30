# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock cache behavior at the seam, cache modes, memory placement and Halation as emulated ARM."""
import json
from pathlib import Path
import struct

import pytest

from x100t_dev import hook_verify, still_effects, stock_image

DEV = hook_verify.ROOT / '.tools/x100t-dev'
BASE = DEV / 'reports'
G = BASE / 'grain-arm'
H = BASE / 'halation'


def load(path):
    return json.loads(Path(path).read_text())


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def test_stock_has_conditional_set_way_operations(image):
    assert image.u32(0x8a064c) >> 28 == 0 and image.u32(0x8a0654) >> 28 == 0


def test_cache_entries_select_the_documented_operations(image):
    assert [image.u32(at) for at in (0x4262c, 0x42634, 0x4263c, 0x42644)] == [0xe3a02004, 0xe3a02001, 0xe3a02002, 0xe3a02003]


def test_primary_is_cleaned_after_begin_before_the_encoder():
    sequence = load(BASE / 'cache/trace3/sequence.json')
    names = load(BASE / 'cache/caller-names.json')
    primary = [index for index, row in enumerate(sequence) if row[0] == 'submit' and row[2] == '0x179aea4'][0]
    assert sequence[primary - 1][0] == 'begin'
    following = [(row[0], names.get(row[1], {}).get('name'), row[2]) for row in sequence[primary + 1:primary + 4]]
    assert following == [('clean invalidate', 'sequence_scaling:sequence_warp_start', '0x0'), ('clean invalidate', 'channel8_submit_request', '0x0'), ('complete', None, '0x179aea4')]


def test_no_stock_range_call_touches_the_plane():
    plane = (0x6a0e7c0, 0x6a0e7c0 + 3264 * 9888)
    for row in load(BASE / 'cache/trace2/run.json')['callers']:
        if row['low'] != '0xffffffff':
            assert int(row['high'], 16) <= plane[0] or int(row['low'], 16) >= plane[1]


@pytest.mark.parametrize('name', ['m0', 'm1b', 'm2'])
def test_cache_modes_keep_the_image(name):
    assert load(G / f'cache/{name}/run.json')['photos'][0]['sha256'] == load(G / 'strong-small/run.json')['photos'][0]['sha256']


def test_moved_code_keeps_earlier_results():
    assert load(G / 'cache/all2/run.json')['photos'][0]['sha256'] == load(G / 'combo0/run.json')['photos'][0]['sha256']
    assert load(G / 'cache/film2/run.json')['photos'][0]['sha256'] == load(G / 'film-acros/run.json')['photos'][0]['sha256']
    assert [p['sha256'] for p in load(G / 'cache/seq2/run.json')['photos']] == [p['sha256'] for p in load(G / 'seq3/run.json')['photos']]


def test_effect_scratch_is_off_the_rejected_range():
    rejected = range(0x7c0000, 0x840000)
    for address in (still_effects.CODE, still_effects.STATE):
        assert address not in rejected


def test_no_source_places_anything_in_the_rejected_range():
    for path in (DEV / 'src/x100t_dev').glob('*.py'):
        if path.name in ('sentinel_probe.py', 'sentinel_extended.py'):
            continue
        assert '0x7c0000' not in path.read_text(encoding='utf8'), path.name


def test_region_constants_are_not_dereferenced():
    classes = load(BASE / 'boot/region-classes.json')['classes']
    assert classes.get('dereferenced', 0) == 0 and classes['compared'] > 0


@pytest.mark.parametrize('name', ['weak', 'medium', 'strong', 'neutral'])
def test_halation_equals_the_oracle(name):
    row = load(H / 'compare.json')[name]
    assert row['differs_from_oracle'] == 0 and row['padding_changed'] == 0 and row['lit'] > 0 and row['changed_bytes'] > 0


def test_halation_jpeg_equals_the_host_jpeg():
    row = load(H / 'composition.json')
    assert row['host_sha'] == row['arm_sha']


def test_three_effects_compose_exactly():
    assert load(H / 'composition.json')['three_effect_differs'] == 0


def test_halation_without_light_sources_is_stock():
    report = load(H / 'chart/run.json')
    assert report['state']['halo_lit'] == 0 and report['photos'][0]['sha256'] == load(G / 'control/run.json')['photos'][0]['sha256']


def test_halation_runs_once_in_raw_jpeg():
    state = load(H / 'rawjpeg/run.json')['state']
    assert state['runs'] == 1 and state['repeats'] == 1


def test_reports_keep_the_safety_statements():
    assert 'PHYSICAL TESTING NOT READY' in (DEV / 'X100T_CACHE_STRATEGY.md').read_text(encoding='utf8')
    assert 'NOT READY' in (DEV / 'X100T_PHYSICAL_TEST_READINESS.md').read_text(encoding='utf8')
    assert 'NO SAFE REGION VERIFIED' in (DEV / 'X100T_HALATION_ARM.md').read_text(encoding='utf8')
