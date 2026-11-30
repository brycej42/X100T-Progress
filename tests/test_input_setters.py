# SPDX-License-Identifier: GPL-2.0-or-later
import json

import pytest

from x100t_dev import input_setters
from x100t_dev.stock_image import ROOT, Region, StockImage, method4


def symbols():
    facts = json.loads((ROOT / 'firmware/x100t/1.11/facts.json').read_text())['facts']
    return facts['mod_symbols']['value']['symbols']


def test_outside_a_unit_refuses_rather_than_reading_zero():
    image = StockImage('t', [Region(0x1000, bytes(16), 'resident')])
    assert image.u32(0x1000) == 0
    with pytest.raises(ValueError):
        image.u32(0x100e)
    with pytest.raises(ValueError):
        image.u32(0x2000)


def test_method4_decodes_overlapping_match():
    # Literal "ab", then a distance-2 length-4 match.
    body = bytes([2]) + b'ab' + bytes([0x80, 0x24])
    fields = (6, 20 + len(body), 1, 0x4000, 4)
    header = b''.join(value.to_bytes(4, 'little') for value in fields)
    assert method4(header + body) == b'ababab'


def test_film_setter_is_identified_by_trace_not_shape(x100t):
    film = input_setters.decode(x100t, 0x9031fc)
    assert (film.trace, film.base + film.offset) == ('eModeFsim', 0xca278c)
    assert input_setters.decode(x100t, 0x9033bc).trace == 'eModeDRange'


def test_x70_reference_setters_match_their_decomp_names(x70):
    assert input_setters.decode(x70, 0x8fe3f4).trace == 'eModeFsim'
    assert input_setters.decode(x70, 0x8fc438).trace == 'eISO'


def test_traces_used_by_the_film_recipe_are_unique_on_x100t(x100t):
    located = input_setters.scan(x100t)
    for trace in ('eModeFsim', 'eModeDRange', 'eISO'):
        assert len(located[trace]) == 1, trace
    assert located['eISO'][0].address == 0x901368


def test_audit_finds_the_recorded_mislabels_and_a_correction_for_each(x100t, x70):
    rows = input_setters.audit(x100t, x70, symbols())
    wrong = [row for row in rows if row['status'] == 'wrong']
    assert len(rows) == 16 and len(wrong) == 12
    corrected = [row for row in wrong if row['correct']]
    assert len(corrected) == 11 and all(row['correct'] != row['recorded'] for row in corrected)
    iso = next(row for row in rows if row['symbol'] == 'ui_input_set_iso')
    assert (iso['recorded_trace'], iso['correct']) == ('eModeFsim', 0x901368)
