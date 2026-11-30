# SPDX-License-Identifier: GPL-2.0-or-later
"""M31 replay tier: edge-case recipe photos with a RAM write watch over the candidate subranges the harness never
touches ([0x4D2000,0x510000) and [0x52F000,0x5A0000)), and the scenario status record. No camera."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None, r['failure']
    return r


@pytest.mark.parametrize('name', ['m31-edge2-iso1600-dr400', 'm31-edge2-page-hidden-c5', 'm31-edge2-maxiso51200-dr400'])
def test_edge_photo_writes_nothing_in_the_stock_only_subranges(name):
    r = run(name)
    w = r['watch']
    assert w['ranges'] == [['0x4d2000', '0x510000'], ['0x52f000', '0x5a0000']]
    assert w['violation'] is None and w['writes'] == {}
    assert r['shots']                                            # a photo was taken


def test_edge_recipes_applied():
    a = run('m31-edge2-iso1600-dr400')['store']['readback']      # editor-iso C3: Astia, DR400, ISO 1600
    assert (a['film'], a['dr']) == (1, 3)
    assert run('m31-edge2-page-hidden-c5')['store']['readback']['film'] == 12


def test_scenario_status_declares_every_unsupported_path():
    s = json.loads((DEV / 'reports/m31-prov/scenarios_status.json').read_text())
    assert set(s['not_exercised']) == {'movie', 'card eject while running', 'language change', 'Wi-Fi button'}
    assert len(s['exercised']) == 4 and '0xaf000 of 0x130000' in s['watched_coverage']


def test_maximum_iso_recipe_is_refused_whole_and_rolled_back():
    """ISO 51200 with DR400: stock's rules refuse it and the transactional recall puts everything back."""
    r = run('m31-edge2-maxiso51200-dr400')
    assert r['store']['iso']['result']['rolled_back'] == 1 and r['store']['iso']['result']['accepted'] == 0
    assert r['store']['readback']['film_set'] == 0 and r['store']['readback']['dr'] == 1
    assert r['photos'] and r['photos'][0]['bytes'] > 0
