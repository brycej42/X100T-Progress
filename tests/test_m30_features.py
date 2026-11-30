# SPDX-License-Identifier: GPL-2.0-or-later
"""M30 replay-tier tests: the HIDE FILMS page drives the emulated mod end to end, recipe EXIF on real recall shots,
and the stock-only scenario session. Runs: reports/custom-run/m30-page-*, reports/m30-prov/scenarios. No camera."""
import io
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
PROV = DEV / 'reports/m30-prov'
PICKERS = ('shooting menu', 'Fn', 'custom', 'Q')


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None, r['failure']
    return r


# ---------------- HIDE FILMS page, end to end ----------------
def test_page_written_card_keeps_recipes_and_records_the_set():
    spec = json.loads((PROV / 'page/hidden.json').read_text())
    settings = json.loads(spec['FUJIMOD/SETTINGS.JSN'])
    assert settings['films'] == {'hidden': [12, 202]}
    assert settings['recipes']['c7'] == 'C7.JSN' and settings['recipes']['c5'] == 'C5.JSN'   # editor ran after the page
    assert json.loads(json.loads((PROV / 'page/unhidden.json').read_text())['FUJIMOD/SETTINGS.JSN'])['films'] == {'hidden': []}


def test_page_hides_in_every_picker_and_the_hidden_film_still_applies():
    full = run('m29-hb-none')['pickers']
    r = run('m30-page-hidden-c5')                              # C5 = Pro Neg. Hi (12), hidden by the page
    for p in PICKERS:
        assert r['pickers'][p] == [k for k in full[p] if k not in (12, 26)], p
    assert r['store']['readback']['film'] == 12 and r['store']['readback']['film_set'] == 12
    assert r['store']['readback'] == run('base1-c5')['store']['readback']
    assert r['patches'] == run('base1-c5')['patches']           # JPEG unaffected by hiding the row


def test_page_unhide_restores_every_row():
    assert run('m30-page-unhidden')['pickers'] == run('m29-hb-none')['pickers']


# ---------------- recipe EXIF on recall shots ----------------
def test_editor_recipe_exif_on_its_recall_shot():
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    spec = json.loads((DEV / 'reports/m26-prov/recipe-recall/editor-iso.json').read_text())
    recipe = E.Recipe.from_json(json.loads(spec['FUJIMOD/RECIPES/I1.JSN']))
    shot = (RUNS / 'm26-ed-iso1/DSCF0001.JPG').read_bytes()
    assert run('m26-ed-iso1')['store']['readback']['film'] == 13                 # the recall applied Classic Chrome
    tagged = X.tag_shot(shot, recipe)
    text = Image.open(io.BytesIO(tagged)).getexif()[0x010E]
    assert text == 'FM:I1 CC DR400 AWB+0+0 H+0S+0C+0Sh+0N+0 ISO800'
    assert Image.open(io.BytesIO(tagged)).tobytes() == Image.open(io.BytesIO(shot)).tobytes()


def test_stock_shot_has_no_recipe_description():
    from PIL import Image
    from x100t_dev import recipe_exif as X
    shot = (RUNS / 'm28-cand-shot/DSCF0001.JPG').read_bytes()                     # --control: no mod, no recipe
    assert 0x010E not in Image.open(io.BytesIO(shot)).getexif()
    assert X.tag_shot(shot, None) == shot


# ---------------- Gates 2-3: stock-only scenarios ----------------
@pytest.fixture(scope='module')
def scenarios():
    return json.loads((PROV / 'scenarios/scenarios.json').read_text())


def test_no_stage_wrote_the_candidate(scenarios):
    assert scenarios['retained_write_bytes'] == 0
    assert all(s['violation'] is None and s['write_pages'] == {} for s in scenarios['stages'])
    assert [s['stage'] for s in scenarios['stages']][:3] == ['boot', 'photo', 'playback']


def test_unsupported_scenarios_are_declared(scenarios):
    assert len(scenarios['not_exercised']) == 2
    assert any('language' in n for n in scenarios['not_exercised']) and any('Wi-Fi' in n for n in scenarios['not_exercised'])


def test_candidate_valued_mmio_writes_have_writers(scenarios):
    rows = scenarios['candidate_valued_mmio_writes']
    assert rows and all(r['writers'] for r in rows)
