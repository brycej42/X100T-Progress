# SPDX-License-Identifier: GPL-2.0-or-later
"""M36 replay tier: the Fn and custom picker routes through bound controls, the edited-slot row fix, regressions of
M35 navigation, and the host-to-emulator card workflow with EXIF (Gate 4). `fsim` in a STATE row is the live film
(inside a C1-C7 edit, the film being edited). No camera."""
import io
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
RUNS = DEV / 'reports/custom-run'
SEPIA, VELVIA, BG, CARD202 = 5, 3, 10, 26


def run(name):
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    assert len({tuple(v) for v in r['pickers'].values()}) == 1
    return r


def live(r):
    return [s['fsim'] for s in r['states']]


def rows(r):
    return r['pickers']['shooting menu']


def test_fn1_is_a_bound_control_and_opens_its_assigned_popup():
    """With Fn1 assigned one row too far (WHITE BALANCE), pressing KEY_FUNCTION3 opened that popup: the route works."""
    r = run('m36-fn-picker')
    assert live(r) == [SEPIA, SEPIA, SEPIA, SEPIA]
    assert (RUNS / 'm36-fn-picker/drive-47-panel.png').exists()


def test_fn_picker_with_a_hidden_current_film():
    r = run('m36-fn-picker2')
    assert live(r) == [SEPIA, BG, BG, BG]                  # opens on hidden Sepia; UP + OK picks Monochrome+G; cancel keeps it
    assert SEPIA not in rows(r)                            # the M35 fix also covers the Fn picker
    assert r['shots'][0]['plane'] == run('m35-fix-pick-up')['shots'][0]['plane']


def test_custom_picker_route():
    r = run('m36-custom-picker')
    assert live(r) == [VELVIA, SEPIA]                      # C1 edit shows its stored Velvia; leaving restores live Sepia
    assert SEPIA in rows(r)


def test_defect_hidden_stored_film_had_no_row_before_the_fix():
    r = run('m36-custom-hidden-stored')
    assert live(r) == [0]                                  # opened on PROVIA: C1's stored Velvia (hidden) had no row


def test_fix_keeps_the_edited_slots_hidden_film():
    r = run('m36-fix-custom-hidden-stored')
    assert live(r) == [VELVIA]                             # opens on the stored Velvia
    assert VELVIA not in rows(r)                           # and drops it again after the edit
    assert r['photos'][0]['sha256'] == run('m36-custom-hidden-stored')['photos'][0]['sha256']


@pytest.mark.parametrize('new,old', [('m36-regress-pick-up', 'm35-fix-pick-up'), ('m36-regress-fn', 'm36-fn-picker2'),
                                     ('m36-regress-q-dial', 'm35-fix-q-dial'), ('m36-exchange-c3', 'm34-exchange-c3')])
def test_navigation_unchanged_by_the_m36_fix(new, old):
    a, b = run(new), run(old)
    assert live(a) == live(b) and rows(a) == rows(b)
    assert a['shots'][0]['plane'] == b['shots'][0]['plane'] and a['photos'][0]['sha256'] == b['photos'][0]['sha256']


def test_exchange_card_recipe_and_restart():
    a, b = run('m36-exchange-c3'), run('m36-exchange-restart')
    assert a['store']['iso']['result']['complete'] == 1 and live(a) == [CARD202] and CARD202 in rows(a)
    assert 'halt' in a and a['nand_sha256']
    assert b['arguments']['recipe_card'] in (None, 'None') and live(b) == [CARD202] and rows(b) == rows(a)
    assert b['photos'][0]['sha256'] == a['photos'][0]['sha256']


@pytest.mark.parametrize('name', ['m36-exchange-c3', 'm36-exchange-restart'])
def test_exif_on_the_card_film_shots(name):
    from PIL import Image
    from x100t_dev import recipe_editor as E, recipe_exif as X
    data = (RUNS / name / 'DSCF0001.JPG').read_bytes()
    r = E.Recipe(name='CARD202', film_simulation='202.JSN')
    tagged = X.tag_shot(data, r)
    assert X.description(tagged) == 'FM:CARD202 C202 DR100 AWB+0+0 H+0S+0C+0Sh+0N+0'
    exif = lambda d: Image.open(io.BytesIO(d)).getexif()
    assert exif(data).get_ifd(0x8769)[0x927C] == exif(tagged).get_ifd(0x8769)[0x927C]
    assert exif(data).get(0x0132) == exif(tagged).get(0x0132)
    assert Image.open(io.BytesIO(data)).tobytes() == Image.open(io.BytesIO(tagged)).tobytes()
    assert X.tag_shot(tagged, r) == tagged
    with pytest.raises(X.ExifError):
        X.insert_description(data, 'R' * 55)
