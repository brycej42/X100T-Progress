# SPDX-License-Identifier: GPL-2.0-or-later
import json
import struct

import pytest

from x100t_dev import mod_candidate, stock_image
from x100t_dev.film_generator_edits import EDITS

REPORTS = mod_candidate.OUTPUT.parent
FILMS = [1, 3, 11, 12, 5, 7, 8, 9, 10, 13]


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


def words(image, address, count):
    return list(struct.unpack(f'<{count}I', image.read(address, count * 4)))


def test_compatibility_table_has_twelve_columns_and_one_row(image):
    assert words(image, 0xa750d4, 12) == [0, 0x24, *FILMS]
    caller = words(image, 0x8a1dd4, 22)
    assert 0xe3a03001 in caller and 0xe3a0300c in caller


def test_bracket_slots_are_three_separate_tables(image):
    stock = stock_image.load('x70-110').read(0xa78624, 64)
    assert sorted(image.find(stock)) == [0xa7e08c, 0xa83678, 0xa843a8]
    assert words(image, 0xb58bd4, 3) == [0xa843a8, 0xa7e08c, 0xa83678]
    assert image.u32(0xb58bcc) == 0xa81c8c


def test_bracket_setters_are_three_named_routines(image):
    assert image.cstring(0xa73f18).strip().startswith('$INPUT eFsimBracket[0]')
    assert image.cstring(0xa73f3c).strip().startswith('$INPUT eFsimBracket[1]')
    assert image.cstring(0xa73f60).strip().startswith('$INPUT eFsimBracket[2]')


def test_menu_descriptor_is_wider_than_the_compiled_abi():
    root = stock_image.ROOT
    x100t = json.loads((root / 'firmware/x100t/1.11/facts.json').read_text())
    x70 = json.loads((root / 'firmware/x70/1.10/facts.json').read_text())
    assert x100t['facts']['menu_tree']['value']['descriptor']['size'] == 44
    assert x70['facts']['menu_tree']['value']['descriptor']['size'] == 36


def test_recorded_check_stops_at_the_descriptor_without_output():
    result = json.loads((REPORTS / 'mod-emu/film-sims/check-result.json').read_text())['result']
    assert result['ok'] is False
    reasons = result['availability'][0]['reasons']
    assert [row['message'] for row in reasons] == ['Located menu descriptor differs from the compiled native Q/Fn ABI']
    assert not list((REPORTS / 'mod-emu').rglob('region-*.bin'))
    assert not list((REPORTS / 'mod-emu').rglob('*.elf'))


def test_generator_edits_apply_to_the_stock_source():
    source = (stock_image.ROOT / 'decomp/mods/lib/films/generate.py').read_text(encoding='utf-8')
    assert all(old in source for old, _ in EDITS)
