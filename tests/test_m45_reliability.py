# SPDX-License-Identifier: GPL-2.0-or-later
"""M45 host tier: the bounded chart route, the clock-mixed grain seed, clean RAW+JPEG, route equivalence, the camera-side
film scene and the stock-menu diagnosis (X100T_M45_PHOTOGRAPHIC_RELIABILITY.md, X100T_M45_STOCK_UI.md). Unit checks of
the route's validation and recorded-output checks; no emulator run, no camera."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import chart_route as R  # noqa: E402
from x100t_dev import test_chart as T  # noqa: E402

RESULTS = json.loads((DEV / 'reports/m45-prov/results.json').read_text())
RUNS = DEV / 'reports/custom-run'
GOOD = dict(plane=0x46a0e7c0, pitch=9888, width=4896, height=3264)


# ---------------- bounded chart route ----------------
@pytest.mark.parametrize('change, reason', [
    (dict(width=0), 'size'), (dict(height=2760), 'size'), (dict(pitch=9790), 'pitch'), (dict(pitch=9890), 'pitch'),
    (dict(pitch=9889), 'pitch'), (dict(plane=0), 'plane'), (dict(plane=0x46a0e7c8), 'plane'),
    (dict(plane=0x40000000 | 0x039c0000), 'reservation'), (dict(plane=0x5ff00000), 'reservation')])
def test_route_refuses_unverified_descriptors(change, reason):
    message = R.validate(dict(GOOD, **change))
    assert message and (reason in message or (reason == 'reservation' and 'outside the recording reservation' in message))


@pytest.mark.parametrize('plane', [0x46a0e7c0, 0x46a0e7f0])
def test_route_accepts_both_measured_planes(plane):
    assert R.validate(dict(GOOD, plane=plane)) is None


@pytest.mark.parametrize('run, plane', [('m45-raw-L-3x2-all', '0x46a0e7f0'), ('m45-raw-S-1x1-off', '0x46a0e7f0'),
                                        ('m45-route-all', '0x46a0e7c0')])
def test_route_wrote_the_chart_into_the_named_plane_only(run, plane):
    evidence = [json.loads(line) for line in (RUNS / run / 'chart-route.jsonl').read_text().splitlines()]
    assert len(evidence) == 1
    e = evidence[0]
    assert e['descriptor']['plane'] == plane and e['descriptor']['pitch'] == hex(9888)
    assert e['outside_unchanged'] and e['active_sha256'] == e['chart_active_sha256']
    begin = json.loads((RUNS / run / 'run.json').read_text())['shots'][0]['state']['log']
    assert {b['plane'] for b in begin} == {plane}


def test_route_failures_are_kept_and_failed_closed():
    for attempt in ('route-attempt1', 'route-attempt2'):
        logs = list((DEV / 'reports/m45-prov' / attempt).glob('*.log'))
        assert logs and all('RouteRefused' in p.read_text(encoding='utf-8', errors='replace') for p in logs)


# ---------------- seeds ----------------
def test_seed_checks():
    assert all(RESULTS['seeds']['checks'].values())


def test_clock_is_logged_and_advances():
    runs = RESULTS['seeds']['runs']
    assert runs['m45-seed0-clock1e8']['state']['clock'] - runs['m45-seed0-clock0']['state']['clock'] == 100000000
    assert runs['m45-seed0-clock0']['state']['clock'] > 0
    assert runs['m45-fixed-a']['state']['last_seed'] == 0x1234abcd


# ---------------- RAW+JPEG ----------------
@pytest.mark.parametrize('label', ['L-3x2', 'S-1x1'])
def test_raw_samples_identical_and_outputs_carry_effects(label):
    row = next(r for r in RESULTS['raw'] if r['label'] == label)
    assert row['same']['cfa_data'] and not row['same']['preview'] and not row['jpeg_same']


# ---------------- route equivalence ----------------
def test_bounded_route_reproduces_m44_jpeg_mode_results():
    for row in RESULTS['route']:
        assert row['identical'], row['new']


# ---------------- camera-side film scene ----------------
def test_film_scene_is_deterministic_and_full_range():
    image = np.asarray(T.film_scene())
    assert image.shape == (480, 720, 3) and image.min() == 0 and image.max() == 255
    assert np.array_equal(image, np.asarray(T.film_scene()))


def test_films_confirmed_and_distinct_on_the_camera_scene():
    films = RESULTS['films']
    for name in ('provia', 'velvia', 'astia', 'eterna', 'classic-neg', 'acros', 'card24'):
        assert films[name]['state']['fsim'] == films[name]['expected_fsim'] and not films[name]['state']['failure']
    for name in ('velvia', 'astia', 'eterna', 'classic-neg', 'acros'):
        assert films[name]['mean_abs_vs_provia'] > 1
    assert len({films[n]['pixels'] for n in ('provia', 'velvia', 'astia', 'eterna', 'classic-neg', 'acros')}) == 6
    assert films['card24_equals_eterna']


# ---------------- stock menu facts ----------------
def test_stock_menus_are_full_and_the_tab_registry_is_as_recorded():
    from x100t_dev import stock_image
    from x100t_dev.film_menu import END
    image = stock_image.load('x100t-111')

    def children(node):
        at, out = image.u32(node + 32), []
        while image.u32(at + 8 * len(out)) != END:
            out.append((image.u32(at + 8 * len(out)), image.u32(at + 8 * len(out) + 4)))
        return out
    assert [len(children(n)) for n in (0xaadd4c, 0xaa1f7c, 0xa853b0)] == [35, 21, 17]
    tabs = children(0xa9f698)
    assert [k for k, _ in tabs] == list(range(0xca, 0xd5))
    assert [n for _, n in tabs] == [0xaadd4c] * 5 + [0xa853b0] * 3 + [0xaa1f7c] * 3
