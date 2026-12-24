# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 12: the FILM ROLL host reference model (reports/m85_tools/film_roll_model.py). HOST ONLY. These are the
acceptance rules a native FILM ROLL must reproduce; they correct M84's per-JPEG count to one frame per completed
original acquisition."""
import importlib.util
import sys
from pathlib import Path

import pytest

# M86 correction (X100T_M86_TEST_INVENTORY.md): importing the m85_tools package installs guard 85, which a later
# milestone's regression guard refuses at collection. The model file has no package dependency, so it is loaded by
# path; the module and every assertion are unchanged.
_spec = importlib.util.spec_from_file_location(
    'm85_film_roll_model', Path(__file__).resolve().parents[1] / 'reports/m85_tools/film_roll_model.py')
_model = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _model
_spec.loader.exec_module(_model)
Refused, Roll = _model.Refused, _model.Roll


def roll(total=12):
    return Roll.load(total, 'Rolloff', 'Vignette Provia')


@pytest.mark.parametrize('kind,frames', [('single', 1), ('raw+jpeg', 1), ('film-bkt', 1), ('iso-bkt', 1), ('wb-bkt', 1),
                                         ('ae-bkt', 3), ('dr-bkt', 3), ('raw-conversion', 0), ('crop', 0), ('resize', 0)])
def test_each_workflow_counts_its_acquisitions(kind, frames):
    r = roll()
    r.workflow(kind)
    assert r.shot == frames


def test_a_film_bracket_is_one_exposure_not_three_jpegs():
    r = roll()
    r.workflow('film-bkt')
    assert (r.shot, r.left) == (1, 11)


def test_continuous_counts_completed_acquisitions():
    r = roll()
    r.workflow('continuous:5', [True, True, False, True, True])
    assert r.shot == 4


def test_failed_write_does_not_count():
    r = roll()
    r.workflow('single', [False])
    assert r.shot == 0 and r.loaded


def test_card_full_inside_ae_bracket_counts_written_frames_only():
    r = roll()
    r.workflow('ae-bkt', [True, False, False])
    assert r.shot == 1


def test_interruption_commits_nothing():
    r = roll()
    r.workflow('single')
    r.interrupted()
    assert r.shot == 1


def test_last_exposure_ends_roll_and_restores_recipe():
    r = roll(12)
    for _ in range(11):
        assert r.workflow('single') == 'Rolloff'
    assert r.workflow('single') == 'Vignette Provia'
    assert (r.loaded, r.outcome, r.shot) == (False, 'COMPLETE', 12)


def test_bracket_crossing_the_end_counts_only_to_the_end():
    r = roll(12)
    for _ in range(10):
        r.workflow('single')
    r.workflow('ae-bkt')
    assert (r.shot, r.outcome) == (12, 'COMPLETE')


def test_early_unload_is_incomplete_and_restores():
    r = roll(24)
    r.workflow('single')
    assert r.unload() == 'Vignette Provia'
    assert (r.outcome, r.shot) == ('INCOMPLETE', 1)
    with pytest.raises(Refused):
        r.workflow('single')


def test_recipe_is_locked_while_loaded():
    r = roll()
    for what in ('film', 'effect', 'recipe'):
        with pytest.raises(Refused):
            r.change_recipe(what)
    for what in ('exposure', 'focus', 'drive', 'image-size'):
        assert r.change_recipe(what)


def test_review_is_suppressed_while_loaded():
    r = roll()
    assert not r.review_shown()
    r.unload()
    assert r.review_shown()


@pytest.mark.parametrize('size', [0, 1, 11, 13, 25, 37, 100])
def test_only_12_24_36(size):
    with pytest.raises(Refused):
        Roll.load(size, 'Rolloff', 'Vignette Provia')
