# SPDX-License-Identifier: GPL-2.0-or-later
"""M35 replay tier: the direct-pick row fix in the emulator (Gate 7), the stock Wi-Fi negative test and whole-candidate
watch (Gates 3, 6, 9), and the movie reconfirmation (Gate 8). `fsim` in a STATE row is the live film. No camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m35-prov'
SEPIA, BG, CARD200, CARD201 = 5, 10, 24, 25
SEPIA_PLANE = '438aea53072058f7'


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    assert len({tuple(v) for v in r['pickers'].values()}) == 1
    return r


def live(r):
    return [s['fsim'] for s in r['states']]


def rows(r):
    return r['pickers']['shooting menu']


def test_cancel_keeps_the_current_hidden_row():
    r = run('m35-fix-pick-cancel')
    assert live(r) == [SEPIA, SEPIA] and SEPIA in rows(r) and r['shots'][0]['plane'][:16] == SEPIA_PLANE


@pytest.mark.parametrize('name,end', [('m35-fix-pick-up', BG), ('m35-fix-pick-up-down', CARD200), ('m35-fix-q-dial', CARD201)])
def test_a_hidden_row_leaves_as_soon_as_the_camera_leaves_it(name, end):
    r = run(name)
    assert live(r)[-1] == end and SEPIA not in rows(r) and 0 not in rows(r) and 26 not in rows(r)


def test_pick_up_down_skips_the_hidden_film():
    assert live(run('m35-fix-pick-up-down')) == [SEPIA, BG, CARD200]


def test_order_is_stocks():
    full = run('m33-fix-unhidden-c1')['pickers']['shooting menu']
    for name in ('m35-fix-pick-cancel', 'm35-fix-pick-up', 'm35-fix-pick-up-down', 'm35-fix-q-dial'):
        got = rows(run(name))
        assert got == [v for v in full if v in got] and len(got) == len(set(got))


def test_image_unchanged_by_the_fix():
    assert run('m35-fix-pick-up')['shots'][0]['plane'] == run('m34-pick-up')['shots'][0]['plane']
    assert run('m35-fix-pick-cancel')['shots'][0]['plane'] == run('m34-pick-cancel')['shots'][0]['plane']


def stock():
    return json.loads((PROV / 'stock-main/scenarios.json').read_text())


def test_stock_wifi_key_is_refused_before_the_firmware():
    s = stock()
    assert any('WLAN key: the physical transport refuses it' in n and 'lacks one checked body input: WLAN' in n
               for n in s['not_exercised'])
    wlan = [x for x in s['stages'] if x['stage'] == 'WLAN key'][0]
    assert wlan['records'] == 0 and wlan['writes'] == {}


def test_stock_session_writes_nothing_in_the_candidate():
    s = stock()
    assert s['candidate_write_bytes'] == 0 and len(s['stages']) == 11
    assert all('CANDIDATE' not in x['writes'] and x['violation'] is None for x in s['stages'])
    assert s['refused']['stage'] == 'card eject' and 'supply off' in s['refused']['error']


def test_stock_recheck_edges_and_language():
    r = json.loads((PROV / 'memory-recheck/recheck.json').read_text())
    assert r['failure'] is None and r['candidate_write_bytes'] == 0
    assert all(s['edge_pages'] == {} for s in r['stages'])
    assert r['stages'][0]['writes']['EDGE_BELOW'] == {'model-bus-write 0x4b0000': 0x20000}


def test_movie_refusal_reconfirmed():
    d = json.loads((PROV / 'movie-warp/warp.json').read_text())
    assert d['failed_law'] == ['0x24, 0x30, 0x48 are zero'] and d['writes'] == 56
    assert (d['registers']['0x30'], d['registers']['0x48']) == ('0x40004', '0x3e003e0')
