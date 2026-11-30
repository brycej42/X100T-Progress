# SPDX-License-Identifier: GPL-2.0-or-later
"""Corpus receipts, the fresh location run, the setter comparison and all-film captures."""
import json
from pathlib import Path

import pytest

from x100t_dev.stock_image import ROOT

REPORTS = Path(__file__).resolve().parents[1] / 'reports'


def report(name):
    return json.loads((REPORTS / name).read_text())


@pytest.mark.parametrize('firmware,functions', [('x100t-111', 43976), ('x70-110', 47439)])
def test_corpus_receipts_and_counts(firmware, functions):
    data = report(f'corpus-verify-{firmware}.json')
    assert data['source_ok'] and sum(unit['functions'] for unit in data['units']) == functions
    for unit in data['units']:
        assert unit['status'] == 'complete' and unit['firmware_matches']
        assert unit['functions'] == unit['asm_files'] == unit['decompiled']


def test_entry_bytes_match_the_firmware():
    units = report('corpus-verify-x100t-111.json')['units']
    assert sum(unit['byte_sample'] - unit['byte_sample_matches'] for unit in units) <= 1


def test_donor_names_cover_most_x100t_functions():
    target = report('donor-report.json')['targets']['x100t-111']
    assert target['from_donor']['named_functions'] / target['functions'] > 0.6


def test_fresh_location_reproduces_recorded_addresses():
    generated = report('mod-target-generated/values.json')['mod_symbols']['value']['symbols']
    facts = json.loads((ROOT / 'firmware/x100t/1.11/facts.json').read_text())['facts']
    recorded = facts['mod_symbols']['value']['symbols']
    shared = set(generated) & set(recorded)
    assert len(shared) == 609 and all(generated[name]['address'] == recorded[name]['address'] for name in shared)


def test_fresh_location_leaves_the_missing_setter_unresolved():
    located = report('mod-target-generated/values.json')['mod_symbols']['value']
    assert 'ui_input_set_af_area_size_y' in located['unresolved']


def test_no_correction_is_contradicted_by_callers():
    rows = [row for row in report('setter-comparison.json') if row['corrected']]
    assert len(rows) == 11
    assert all(row['caller_vote']['corrected_score'] >= row['caller_vote']['recorded_score'] for row in rows)


def test_caller_counts_favor_corrections():
    rows = [row['caller_vote'] for row in report('setter-comparison.json') if row['corrected']]
    corrected = sum(vote['corrected_callers'] == vote['x70_callers'] for vote in rows)
    recorded = sum(vote['recorded_callers'] == vote['x70_callers'] for vote in rows)
    assert corrected > recorded


def captures():
    return report('film-capture-all/film-capture.json')


def test_all_eleven_films_give_distinct_jpegs():
    data = captures()
    assert data['failure'] is None and len({row['sha256'] for row in data['rows']}) == 11


def test_monochrome_filters_order_the_red_patch_as_filters_should():
    red = {row['fsim']: row['patches'][0][0] for row in captures()['rows']}
    assert red[8] > red[9] > red[7] > red[10]   # R, Ye, none, G


def test_known_gap_sepia_tint_is_uploaded_but_not_rendered():
    rows = report('rec-sweep-1/rec-sweep.json')['rows']
    sepia = next(row for row in rows if row['fsim'] == 5)['uploaded']
    assert (sepia['0x628'], sepia['0x62c'], sepia['0x63c']) == ('0x200', '0x1f880088', '0x100010')
    patches = {row['fsim']: row['patches'] for row in captures()['rows']}
    assert patches[5] == patches[7]
