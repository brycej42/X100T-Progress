# SPDX-License-Identifier: GPL-2.0-or-later
"""M41 host tier: the X100T fact package (reports/m41_tools/x100t_fact_package.py) re-derived from firmware bytes, and
checked against the recorded package. Static and recorded-output checks only; no emulator run, no camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports/m41_tools'))
import x100t_fact_package as F  # noqa: E402

PACKAGE = json.loads((DEV / 'reports/m41-prov/x100t_fact_package.json').read_text())


@pytest.fixture(scope='module')
def x100t():
    return F.units('x100t-111', ('resident', 'resident-module'))


@pytest.fixture(scope='module')
def x70():
    return F.units('x70-110', ('resident', 'resident-module'))[1]


def test_package_identifies_the_firmware():
    assert PACKAGE['schema'] == 'x100t-fact-package-1'
    assert PACKAGE['firmware'] == 'x100t-111' and PACKAGE['firmware_sha256'] == F.FIRMWARE_SHA256


def test_film_slots_point_to_fourteen_row_tables(x100t):
    image, _ = x100t
    recorded = {f['fact']: f for f in PACKAGE['film_library']['facts']}
    for name, slot, table in [('ui_film_conversion_slot', 0xb58bcc, None), ('ui_film_bracket_0_conversion_slot', 0xb58bd4, 0xa843a8),
                              ('ui_film_bracket_1_conversion_slot', 0xb58bd8, 0xa7e08c), ('ui_film_bracket_2_conversion_slot', 0xb58bdc, 0xa83678)]:
        assert recorded[name]['address'] == hex(slot)
        assert recorded[name]['table_rows_0_to_13'] and recorded[name]['table_terminator_ffff']
        if table is not None:
            assert image.u32(slot) == table


def test_compatibility_tables_are_loaded_by_movw(x100t):
    _, u = x100t
    assert F.text(u, 0x8a1e1c) == ('movw', 'r2, #0x50d4')
    assert F.text(u, 0x8a1e24) == ('movw', 'r3, #0x52a8')


def test_per_mode_setters_reproduce_on_x100t(x100t):
    _, u = x100t
    hits = F.per_mode_setters(u)
    assert {k: [h['setter'] for h in v] for k, v in hits.items()} == {
        '0x195': ['#0x90326c'], '0x196': ['#0x9032dc'], '0x197': ['#0x90334c']}
    assert all(F.entry_of(u, int(v[0]['site'], 16)) == F.INITIALIZER for v in hits.values())
    tails = [F.setter_tail(u, int(v[0]['setter'][1:], 16)) for v in hits.values()]
    assert [t['offset'] for t in tails] == ['0x684', '0x688', '0x68c']
    assert {t['base'] for t in tails} == {'0xca2704'} == {F.setter_tail(u, F.SET_FSIM)['base']}
    assert all(t['instructions'] == 28 for t in tails)


def test_per_mode_pattern_does_not_match_the_paired_x70(x70):
    assert F.per_mode_setters(x70) == {'0x195': [], '0x196': [], '0x197': []}


def test_recorded_layout_is_per_mode_with_three_slots():
    layout = PACKAGE['film_library']['bracket_layout']
    assert layout['slots'] == 3 and layout['layout'] == 'per-mode'
    assert layout['one_contiguous_word_array'] and layout['same_base_as_ui_input_set_fsim']


def test_still_timer_reload_is_formed_in_kernel_code():
    _, kernel = F.units('x100t-111', ('kernel',))
    assert F.text(kernel, 0x40c3c) == ('mvn', 'r2, #0x6e000')
    assert F.text(kernel, 0x40c44) == ('movw', 'r3, #0x7530')
    assert F.text(kernel, 0x40c48) == ('str', 'r3, [r2, #-0xffb]')
    assert (0xffffffff ^ 0x6e000) - 0xffb == 0xfff91004
    assert PACKAGE['still_passes']['still_timer_reload']['value'] == 0x7530 == 30000


@pytest.mark.parametrize('run', F.RAFS)
def test_raf_preview_is_1920_wide(run):
    preview = F.raf_preview(run)
    assert preview['magic'] == 'FUJIFILMCCD-RAW ' and (preview['width'], preview['height']) == (1920, 1280)


def test_unverified_fields_stay_labelled():
    still = PACKAGE['still_passes']
    assert 'not verified' in still['uncached_alias']['status']
    assert still['kernel_tick_word_address']['value'] is None and still['kernel_tick_word_address']['status'] == 'UNKNOWN'
    assert (still['still_plane_max_width']['value'], still['still_plane_max_height']['value'],
            still['still_plane_max_pitch']['value']) == (4896, 3264, 9888)


@pytest.mark.parametrize('fact, x100t_consumer, x70_consumer', [
    ('ui_film_compatibility_keys', '0x8a1dd4', '0x8a22d0'), ('ui_film_compatibility_rules', '0x8a1dd4', '0x8a22d0')])
def test_compatibility_tables_have_one_shared_consumer(fact, x100t_consumer, x70_consumer):
    recorded = {f['fact']: f for f in PACKAGE['film_library']['facts']}[fact]['consumer']
    assert recorded['consumers'] == [x100t_consumer] and recorded['x70_consumers'] == [x70_consumer]
    assert len(recorded['sites']) == 1 and len(recorded['x70_sites']) == 1
    assert recorded['x70_mnemonic_similarity'] >= 0.9


def test_compatibility_consumer_is_rederived(x100t):
    _, u = x100t
    assert F.materializations(u, F.KEYS) == [0x8a1e1c] and F.materializations(u, F.RULES) == [0x8a1e24]
    assert F.entry_of(u, 0x8a1e1c) == F.entry_of(u, 0x8a1e24) == 0x8a1dd4


def test_upstream_bracket_setter_is_a_single_field_setter(x100t):
    _, u = x100t
    tail = F.setter_tail(u, F.UPSTREAM_BRACKET_SETTER)
    assert (tail['base'], tail['offset']) == ('0xca2704', '0x16c')
    assert PACKAGE['film_library']['bracket_layout']['upstream_ui_input_set_film_simulation_bracket']['tail'] == tail
