# SPDX-License-Identifier: GPL-2.0-or-later
import json

from x100t_dev import mod_candidate


def test_classify_prefers_trace_evidence_over_shape():
    symbols = {'ui_input_set_x': dict(kind='function', address=0x10, reference_address=0x20, grade='same-code')}
    setters = [dict(symbol='ui_input_set_x', status='wrong', correct=0x30)]
    row = mod_candidate.classify(symbols, {0x10}, {'0x20': dict(x100t='0x10')}, setters)['ui_input_set_x']
    assert (row['verdict'], row['candidate']) == ('trace-corrected', '0x30')


def test_classify_flags_a_shape_conflict():
    symbols = {'f': dict(kind='function', address=0x10, reference_address=0x20)}
    assert mod_candidate.classify(symbols, {0x10}, {'0x20': dict(x100t='0x14')}, [])['f']['verdict'] == 'shape-conflict'


def test_classify_flags_an_address_that_is_not_a_function():
    symbols = {'f': dict(kind='function', address=0x10, reference_address=0x20)}
    assert mod_candidate.classify(symbols, set(), {}, [])['f']['verdict'] == 'not-a-corpus-entry'


def test_candidate_report_matches_the_documented_counts():
    report = json.loads((mod_candidate.OUTPUT / 'validation.json').read_text())
    verdicts = report['verdicts']
    assert report['function_symbols'] == sum(verdicts.values()) == 529
    assert (verdicts['trace-corrected'], verdicts['trace-verified']) == (11, 4)
    assert all(not row['overlaps_loaded_units'] and not row['overlaps_bss'] for row in report['placement'])


def test_candidate_is_marked_and_overrides_the_wrong_iso_symbol():
    candidate = json.loads((mod_candidate.OUTPUT / 'x100t-111.candidate.json').read_text())
    assert candidate['status'].startswith('LOCAL CANDIDATE')
    assert candidate['symbol_overrides']['ui_input_set_iso'] == '0x901368'
