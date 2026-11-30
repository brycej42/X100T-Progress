# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 replay tier: stock-only sessions watched over the whole candidate (reports/m32-prov/scenarios), the patched
language positive control, and the movie refusal recorded before the stop. No camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
SC = DEV / 'reports/m32-prov/scenarios'
STOPPED = DEV / 'reports/m32-prov/scenarios-stopped'
STAGES = ['boot', 'menu walk', 'photo', 'extended playback', 'film bracket', 'photo after bracket', 'language change',
          'language restore', 'wireless settings page', 'WLAN key', 'card eject']


def load(path):
    return json.loads((path / 'scenarios.json').read_text())


def test_watch_covers_the_whole_candidate_and_both_edges():
    m = load(SC / 'main')
    assert m['watch'] == [['0x4cf000', '0x641000']] and m['candidate'] == ['0x4d0000', '0x600000']


def test_main_session_writes_nothing_in_the_candidate():
    m = load(SC / 'main')
    assert [s['stage'] for s in m['stages']] == STAGES
    for s in m['stages']:
        assert 'CANDIDATE' not in s['writes'] and s['candidate_records'] == [] and s['violation'] is None, s['stage']
    assert m['candidate_write_bytes'] == 0


@pytest.mark.parametrize('stage', ['language change', 'language restore'])
def test_language_change_reloads_only_the_bank(stage):
    s = [x for x in load(SC / 'main')['stages'] if x['stage'] == stage][0]
    assert s['writes'] == {'BANK': {'model-bus-write 0x600000': 0x20000, 'model-bus-write 0x620000': 0x20000}}
    assert s['language_before'] != s['language_after']


def test_language_returns_to_the_start():
    st = {x['stage']: x for x in load(SC / 'main')['stages']}
    assert st['language change']['language_before'] == st['language restore']['language_after'] == '00000000'
    assert st['language change']['language_after'] == '0d000000'


def test_boot_edge_blocks_abut_the_candidate():
    boot = load(SC / 'main')['stages'][0]
    assert boot['writes']['EDGE_BELOW'] == {'model-bus-write 0x4b0000': 0x20000}
    assert boot['writes']['EDGE_ABOVE'] == {'model-bus-write 0x640000': 0x20000}


def test_unsupported_paths_are_recorded():
    m = load(SC / 'main')
    assert m['refused']['stage'] == 'card eject' and 'supply off' in m['refused']['error']
    assert any(n.startswith('WLAN key') for n in m['not_exercised'])
    movie = load(STOPPED / 'movie')
    assert movie['refused']['stage'] == 'movie' and 'packed422' in movie['refused']['error']
    assert movie['candidate_write_bytes'] == 0


def test_patched_language_control_is_caught():
    p = load(SC / 'patched-language')
    assert p['harness_patch']['destination'] == '0x5e0000' and len(p['harness_patch']['rows']) == 35
    s = p['stages'][1]
    assert s['writes']['CANDIDATE'] == {'model-bus-write 0x5e0000': 0x20000}
    assert s['candidate_records'][0]['physical'] == '0x5e0000'
    assert p['candidate_write_bytes'] == 0x20000                    # the watch flags the injected overlap


def test_candidate_valued_registers_recur_without_candidate_writes():
    m = load(SC / 'main')
    assert len(m['candidate_valued_mmio_writes']) == 15 and m['candidate_write_bytes'] == 0


RUNS = DEV / 'reports/custom-run'


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    return r


def test_hidden_film_output_is_unchanged():
    h, u = run('m32-page-hidden-c5-full'), run('m32-page-unhidden-c5-full')
    assert h['store']['readback']['film'] == u['store']['readback']['film'] == 12
    assert h['photos'][0]['sha256'] == u['photos'][0]['sha256']
    assert h['shots'][0]['plane'] == u['shots'][0]['plane']


def test_known_defect_hidden_current_film_has_no_picker_row():
    """M32 finding, recorded in the M32 runs: rows published only when SETTINGS.JSN loaded, so a recipe that then selected a
    hidden film left the current film without a row in every picker. Fixed in M33 (fx_film_rows_follow); these recorded
    runs stay as the pre-fix evidence, and test_m33_scenarios checks the fixed behavior."""
    h, u = run('m32-page-hidden-c5-full'), run('m32-page-unhidden-c5-full')
    assert h['store']['readback']['film_set'] == 12
    assert all(12 not in rows for rows in h['pickers'].values())
    assert all(12 in rows for rows in u['pickers'].values())


def test_mod_cpu_stores_are_seen_by_the_full_candidate_watch():
    """Positive control (mod loaded by design): CPU stores from mod code inside the candidate are recorded with PCs."""
    w = run('m32-page-unhidden-c5-full')['watch']
    assert w['ranges'] == [['0x4d0000', '0x600000']]
    assert w['writes'] and any('pc=0x4d0' in k for k in w['writes'])


def test_reader_trace_ties_the_edge_blocks_to_runtime_sites():
    t = json.loads((DEV / 'reports/m32-prov/reader-trace/trace.json').read_text())
    hits = {(h['pc'], h['stage']): h for h in t['hits']}
    f16, f19 = hits[('0x94e23c', 'boot')], hits[('0x94e350', 'boot')]
    assert (int(f16['r2'], 16) + int(f16['r1'], 16) * 0x20000) == 0x4D0000       # ends exactly at the candidate
    assert (f19['r2'], f19['r1']) == ('0x640000', '0x5')
    writes = {(w['physical'], w['size']) for w in t['writes']}
    assert {('0x490000', 0x20000), ('0x4b0000', 0x20000), ('0x640000', 0x20000)} <= writes
    assert all(not (0x4D0000 <= int(w['physical'], 16) < 0x600000) for w in t['writes'])
