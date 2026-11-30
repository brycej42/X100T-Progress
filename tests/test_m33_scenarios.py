# SPDX-License-Identifier: GPL-2.0-or-later
"""M33 replay tier: the hide-films picker defect before the fix and its absence after, image output unchanged, persistence
across power-off, recipe EXIF on the new shots, and the stock-only memory recheck. No camera."""
import io
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
RUNS = DEV / 'reports/custom-run'
SEPIA, PROVIA, VELVIA, CARD202 = 5, 0, 3, 26                 # card IDs 200-215 are values 24-39 inside the camera


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    return r


def rows(r):
    p = r['pickers']
    assert set(p) == {'shooting menu', 'Fn', 'custom', 'Q'} and len({tuple(v) for v in p.values()}) == 1
    return p['shooting menu']


@pytest.mark.parametrize('name,film', [('m33-prefix-hide3-c1', SEPIA), ('m33-prefix-hide3-c3', CARD202)])
def test_defect_reproduced_before_the_fix(name, film):
    r = run(name)
    assert r['store']['readback']['film_set'] == film and film not in rows(r)


@pytest.mark.parametrize('name,film', [('m33-fix-hide3-c1', SEPIA), ('m33-fix-hide3-c3', CARD202), ('m33-fix-hide3-c2', PROVIA),
                                       ('m33-fix-restart-c1', SEPIA), ('m33-fix-allhidden-c1', SEPIA)])
def test_current_hidden_film_has_its_row_after_the_fix(name, film):
    r = run(name)
    got = rows(r)
    assert r['store']['readback']['film_set'] == film and got.count(film) == 1
    assert len(got) == len(set(got))


def test_rows_keep_stocks_order():
    full = rows(run('m33-fix-unhidden-c1'))
    for name in ('m33-fix-hide3-c1', 'm33-fix-hide3-c3', 'm33-fix-hide3-c2'):
        got = rows(run(name))
        assert got == [v for v in full if v in got]                 # a subsequence of the unhidden order


def test_other_hidden_films_stay_hidden():
    for name in ('m33-fix-hide3-c1', 'm33-fix-hide3-c3', 'm33-fix-hide3-c2'):
        r = run(name)
        current = r['store']['readback']['film_set']
        assert {PROVIA, SEPIA, CARD202} - {current} <= set(range(64)) - set(rows(r))


def test_switching_to_a_visible_film_drops_the_hidden_row():
    r = run('m33-fix-hide3-c1-then-c4')
    assert r['store']['readback']['film_set'] == VELVIA
    assert SEPIA not in rows(r) and PROVIA not in rows(r) and CARD202 not in rows(r)


def test_no_film_hidden_is_unchanged_by_the_fix():
    old = run('m32-page-unhidden-c5-full')['pickers']['shooting menu']
    new = rows(run('m33-fix-unhidden-c1'))
    assert sorted(old) == sorted(new) and new == [v for v in old if v in new]


def test_all_hidden_keeps_the_current_film_only():
    assert rows(run('m33-fix-allhidden-c1')) == [SEPIA]


@pytest.mark.parametrize('a,b', [('m33-prefix-hide3-c1', 'm33-fix-hide3-c1'), ('m33-prefix-hide3-c3', 'm33-fix-hide3-c3'),
                                 ('m33-fix-hide3-c1', 'm33-fix-unhidden-c1'), ('m33-fix-hide3-c1', 'm33-fix-allhidden-c1'),
                                 ('m33-fix-hide3-c1', 'm33-fix-restart-c1')])
def test_jpeg_output_is_byte_identical(a, b):
    assert run(a)['photos'][0]['sha256'] == run(b)['photos'][0]['sha256']
    assert run(a)['shots'][0]['plane'] == run(b)['shots'][0]['plane']


def test_restart_kept_the_film_through_power_off():
    first = run('m33-fix-hide3-c1')
    assert 'halt' in first and first['nand_sha256']
    restart = run('m33-fix-restart-c1')
    assert restart['arguments']['recipe_card'] in (None, 'None') and restart['store']['readback']['film_set'] == SEPIA


@pytest.mark.parametrize('name', ['m33-fix-hide3-c1', 'm33-fix-hide3-c3', 'm33-fix-restart-c1'])
def test_recipe_exif_on_the_new_shots(name):
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = (RUNS / name / 'DSCF0001.JPG').read_bytes()
    tagged = X.tag_shot(data, E.Recipe(name='SEPIA', film_simulation='Sepia'))
    assert X.description(tagged).startswith('FM:SEPIA SEP ')
    mk = lambda d: Image.open(io.BytesIO(d)).getexif().get_ifd(0x8769)[0x927C]
    assert mk(data) == mk(tagged)
    assert Image.open(io.BytesIO(data)).tobytes() == Image.open(io.BytesIO(tagged)).tobytes()
    assert X.tag_shot(tagged, E.Recipe(name='SEPIA', film_simulation='Sepia')) == tagged


def test_stock_memory_recheck_after_the_fix():
    r = json.loads((DEV / 'reports/m33-prov/memory-recheck/recheck.json').read_text())
    assert r['failure'] is None and r['candidate_write_bytes'] == 0
    assert [s['stage'] for s in r['stages']] == ['boot', 'language change', 'language restore']
    for s in r['stages']:
        assert 'CANDIDATE' not in s['writes'] and s['edge_pages'] == {} and s['violation'] is None
    for s in r['stages'][1:]:
        assert s['writes'] == {'BANK': {'model-bus-write 0x600000': 0x20000, 'model-bus-write 0x620000': 0x20000}}
        assert s['language_before'] != s['language_after']
    assert r['stages'][0]['writes']['EDGE_BELOW'] == {'model-bus-write 0x4b0000': 0x20000}
