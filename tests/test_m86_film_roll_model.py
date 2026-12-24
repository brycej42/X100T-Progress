# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 14: FILM ROLL host model extensions (reports/m86_tools/film_roll_model.py). HOST ONLY. M85's 27 tests
(tests/test_m85_film_roll_model.py) stay unchanged and still run against M85's model."""
import importlib.util
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[1] / 'reports/m86_tools/film_roll_model.py'
_spec = importlib.util.spec_from_file_location('m86_film_roll_model', _PATH)
model = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(model)
Roll, Card, Camera, Refused = model.Roll, model.Card, model.Camera, model.Refused


def camera(recipe='MINE'):
    return Camera(Card(), recipe)


# -- acquisition identity -----------------------------------------------------------------------------------------------
def test_a_duplicated_notification_counts_once():
    roll = Roll.load(12, 'KODAK', 'MINE')
    assert roll.exposure(7) and not roll.exposure(7)
    assert roll.shot == 1 and roll.left == 11


def test_an_unwritten_acquisition_counts_nothing():
    roll = Roll.load(12, 'KODAK', 'MINE')
    assert not roll.exposure(1, written=False)
    assert roll.shot == 0


def test_partial_ae_bracket_counts_written_acquisitions_only():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('ae-bkt', [1, 2, 3], written=[True, False, False])     # card full after the first frame
    assert cam.roll.shot == 1
    assert len(cam.card.photos) == 1


def test_a_film_bracket_is_one_exposure():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('film-bkt', [10])
    assert cam.roll.shot == 1


def test_a_failed_acquisition_leaves_the_roll():
    cam = camera()
    cam.load(24, 'KODAK')
    cam.shoot('single', [1], written=[False])
    assert cam.roll.shot == 0 and cam.roll.left == 24


# -- persistence --------------------------------------------------------------------------------------------------------
def test_the_record_round_trips():
    roll = Roll.load(36, 'PORTRA', 'MINE', lock=False, review=True)
    roll.exposure(5)
    parsed, generation = Roll.parse(roll.record(9))
    assert generation == 9
    assert (parsed.total, parsed.shot, parsed.recipe, parsed.previous_recipe, parsed.lock, parsed.review, parsed.last_id) == \
        (36, 1, 'PORTRA', 'MINE', False, True, 5)


def test_a_torn_record_falls_back_to_the_other_copy():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('single', [1])
    cam.roll.exposure(2)
    cam.card.save(cam.roll, torn=True)
    assert cam.power_cycle().shot == 1


@pytest.mark.parametrize('damage', ['flip', 'zero', 'short'])
def test_a_corrupt_record_is_refused(damage):
    data = bytearray(Roll.load(12, 'KODAK', 'MINE').record(1))
    if damage == 'flip':
        data[10] ^= 1
    elif damage == 'zero':
        data = bytearray(len(data))
    else:
        data = data[:-1]
    assert Roll.parse(bytes(data)) is None


def test_both_copies_bad_means_no_roll():
    card = Card(copies=[bytes(64), b'garbage'])
    assert card.boot() is None


def test_power_lost_before_the_record_leaves_the_exposure_uncounted():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('single', [1])
    roll = cam.shoot('single', [2], power_lost_before_record=True)
    assert roll.shot == 1
    assert ('single', 2) in cam.card.photos               # the photo is kept


def test_repeated_cold_boots_keep_the_count():
    cam = camera()
    cam.load(24, 'KODAK')
    cam.shoot('continuous:3', [1, 2, 3])
    for _ in range(5):
        assert cam.power_cycle().shot == 3
    assert cam.recipe == 'KODAK'


# -- card replacement ---------------------------------------------------------------------------------------------------
def test_another_card_has_its_own_roll_or_none():
    cam = camera()
    first = cam.card
    cam.load(12, 'KODAK')
    cam.shoot('single', [1, 2][:1])
    assert cam.replace_card(Card()) is None
    assert cam.recipe == 'MINE'
    resumed = cam.replace_card(first)
    assert resumed.shot == 1 and cam.recipe == 'KODAK'


# -- ending -------------------------------------------------------------------------------------------------------------
def test_the_last_exposure_completes_and_restores():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('continuous:12', list(range(12)))
    assert cam.roll.outcome == 'COMPLETE' and cam.recipe == 'MINE'
    assert cam.power_cycle() is None and cam.recipe == 'MINE'


def test_an_exposure_after_completion_is_not_counted():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('continuous:13', list(range(13)))
    assert cam.roll.shot == 12 and len(cam.card.photos) == 13


def test_a_roll_that_ended_while_off_restores_on_boot():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('continuous:11', list(range(11)))
    cam.roll.exposure(99)                                  # the last frame's record written ...
    cam.card.save(cam.roll)                                # ... and power lost before the restore was recorded
    cam.recipe = 'KODAK'
    assert cam.power_cycle() is None and cam.recipe == 'MINE'
    cam.recipe = 'LATER'                                   # a later manual change survives the next boot
    cam.power_cycle()
    assert cam.recipe == 'LATER'


def test_cancel_is_incomplete_and_deletes_nothing():
    cam = camera()
    cam.load(36, 'KODAK')
    cam.shoot('single', [1])
    cam.shoot('raw+jpeg', [2])
    photos = list(cam.card.photos)
    assert cam.unload() == 'MINE'
    assert cam.roll.outcome == 'INCOMPLETE' and cam.roll.shot == 2
    assert cam.card.photos == photos


def test_a_new_roll_starts_at_zero():
    cam = camera()
    cam.load(12, 'KODAK')
    cam.shoot('single', [1])
    cam.unload()
    assert cam.load(12, 'KODAK').shot == 0


def test_a_second_load_is_refused_while_loaded():
    cam = camera()
    cam.load(12, 'KODAK')
    with pytest.raises(Refused):
        cam.load(24, 'PORTRA')


# -- settings -----------------------------------------------------------------------------------------------------------
def test_the_lock_can_be_turned_off_and_marks_a_change():
    roll = Roll.load(12, 'KODAK', 'MINE', lock=False)
    assert roll.change_recipe('film')
    assert roll.recipe_changed


def test_the_lock_refuses_by_default():
    with pytest.raises(Refused):
        Roll.load(12, 'KODAK', 'MINE').change_recipe('effect')


def test_review_is_suppressed_unless_chosen():
    assert not Roll.load(12, 'K', 'M').review_shown()
    assert Roll.load(12, 'K', 'M', review=True).review_shown()


@pytest.mark.parametrize('size', [12, 24, 36])
def test_remaining_counts_down_to_zero(size):
    roll = Roll.load(size, 'K', 'M')
    for i in range(size):
        assert roll.left == size - i
        roll.exposure(i)
    assert roll.left == 0


def test_new_file_workflows_use_no_frame():
    cam = camera()
    cam.load(12, 'KODAK')
    for kind in ('raw-conversion', 'crop', 'resize'):
        cam.roll.workflow(kind)
    assert cam.roll.shot == 0
