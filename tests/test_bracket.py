# SPDX-License-Identifier: GPL-2.0-or-later
"""Film bracket stall without a detector result, bracket structure, Fn selection and the Q dial gap.

Recorded emulator runs and firmware bytes. These runs have no detector result, which is what
stalls the bracket. Capture with the declared result is covered by test_film_bracket.py.
"""
import json
from pathlib import Path
import struct

import pytest

from x100t_dev import film_menu, film_processing_compare as compare, hook_verify, stock_image

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
BRACKET, PERSIST, QFN = BASE / 'bracket', BASE / 'persist', BASE / 'qfn'
INPUT_BASE = 0xca2704
CODE_TABLES = 0xb58580


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def rows(name):
    return json.loads((BRACKET / name / 'functions.json').read_text())['rows']


def events(name):
    return json.loads((BRACKET / name / 'trace.json').read_text())['events']


def ui(name):
    return [(row['event'], row['token']) for row in events(name) if row['kind'] == 'ui' and row['stage'] != 'idle']


def test_stock_single_capture_saves_and_stock_bracket_does_not():
    single = json.loads((BRACKET / 'single.log').read_text().splitlines()[-1])
    bracket = json.loads((BRACKET / 'bkt.log').read_text().splitlines()[-1])
    assert len(single['photos']) == 1 and bracket['photos'] == []
    assert single['failure'] is None and bracket['failure'] is None


def test_first_divergence_is_the_s2_handler_and_request():
    single, bracket = [row[0] for row in rows('single7')], [row[0] for row in rows('bkt7')]
    assert '0x111f8c8' in single and '0x111f8c8' not in bracket
    assert '0x111fb98' in bracket and '0x111fb98' not in single
    assert ('0x839', '0x20e0001') in ui('single') and ('0x839', '0x2030001') in ui('bkt')


def test_stalled_bracket_never_acknowledges_a_frame():
    assert ('0x83b', '0x20e0001') in ui('single')
    assert not [row for row in ui('bkt') if row[0] == '0x83b']
    started = {row['machine'] for row in events('bkt') if row['kind'] == 'rec' and row['stage'] == 'full'}
    assert not {20, 48, 51, 52} & started


def test_bracket_stops_with_machine_93_waiting():
    states = json.loads((BRACKET / 'bkt8/run.json').read_text())['states']
    assert states[93] == 2
    assert json.loads((BRACKET / 'single8/run.json').read_text())['states'][93] == 0


def test_capture_engine_operation_differs():
    single = [row for row in rows('single7') if row[0] == '0x11a142c']
    bracket = [row for row in rows('bkt7') if row[0] == '0x11a142c']
    assert single[0][1] == '0x0' and bracket[0][1] == '0x1'
    assert any(row[0] == '0x1156650' for row in rows('single7'))
    assert not any(row[0] == '0x1156650' for row in rows('bkt7'))


def test_holding_s2_does_not_change_the_stall():
    report = json.loads((BRACKET / 'bkt-hold/run.json').read_text())
    assert report['photos'] == []
    assert not [row for row in ui('bkt-hold') if row[0] == '0x83b']


def test_setting_ids_select_three_conversion_slots(image):
    for setting, table in ((0x195, 0xa843a8), (0x196, 0xa7e08c), (0x197, 0xa83678)):
        assert image.u32(CODE_TABLES + setting * 4) == table
    assert image.u32(CODE_TABLES + 0x193 * 4) == 0xa81c8c


@pytest.mark.parametrize('entry,offset,slot', [(0x90326c, 0x684, 0), (0x9032dc, 0x688, 1), (0x90334c, 0x68c, 2)])
def test_three_setters_store_three_input_words(image, entry, offset, slot):
    assert image.u32(entry) == 0xe92d4830
    assert image.cstring(0xa73f18 if slot == 0 else 0xa73f3c if slot == 1 else 0xa73f60).strip().endswith(f'[{slot}] %s->%s')
    words = [image.u32(entry + index * 4) for index in range(32)]
    assert 0xe5830000 | offset | 4 << 12 in words


def test_slots_are_not_the_x70_six_slot_layout():
    assert len(film_menu.BRACKET_NODES) == 3


def test_bracket_configuration_survives_a_stock_power_cycle():
    assert json.loads((BASE / 'shutdown/bracket/shutdown.json').read_text())['brackets'] == [0, 14, 1]
    assert json.loads((PERSIST / 'bracket-boot/start.json').read_text())['brackets'] == [0, 14, 1]


def test_missing_adapter_resets_only_the_added_bracket_slot():
    assert json.loads((PERSIST / 'bracket-none/start.json').read_text())['brackets'] == [0, 0, 1]


def test_fn_selects_eterna_natively():
    report = json.loads((QFN / 'fn-eterna/keys.json').read_text())
    assert [row['fsim'] for row in report['rows']][-2:] == [14, 14]
    assert report['adapter']['trigger'] == 0xffffffff
    assert report['photos'][-1]['patches'][0] == [54.63, 23.63, 28.63]
    words = compare.words(report['words'])
    assert all(words[key] == value for key, value in compare.predicted(compare.profiles()[14]).items())


def test_q_dial_has_no_checked_input():
    assert 'Physical dial lacks checked direction actions and inputs: command_dial' in (QFN / 'q1.log').read_text()


def test_x100t_dial_rows_differ_from_x70_gpio_rows(image):
    first = struct.unpack('<7I', image.read(0xb66aa0, 28))
    assert first[0] == 0x2b and first[2] == 0x101 and first[3] == 0xb66bec
    x70 = stock_image.load('x70-110')
    assert struct.unpack('<7I', x70.read(11941356, 28))[2:4] == (0x200, 0x30008)


def test_editor_contract_inventory_exists():
    result = json.loads((QFN / 'editor-contracts.json').read_text())
    assert result['lib/menu']['unlocated'] > 0 and result['lib/resources']['unlocated'] > 0
