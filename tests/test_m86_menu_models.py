# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 host models: the FILM ROLL menu proposal and C1-C7 names."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'reports'))
from m86_tools import custom_names as N  # noqa: E402
from m86_tools.film_roll_menu import ROWS, Menu  # noqa: E402
from m86_tools.film_roll_model import Camera, Card, Refused  # noqa: E402


def menu():
    return Menu(Camera(Card(), 'OLD'), ['PORTRA', 'TRI-X'])


def loaded(size='12', **values):
    m = menu()
    m.choose('SELECT RECIPE', 'PORTRA')
    for row, value in values.items():
        m.choose(row.replace('_', ' '), value)
    m.choose('ROLL', size)
    return m


def test_a_roll_needs_a_recipe():
    m = menu()
    assert not m.enabled('ROLL') and m.value('ROLL') == 'OFF'
    with pytest.raises(Refused):
        m.choose('ROLL', '12')


@pytest.mark.parametrize('size', ['12', '24', '36'])
def test_loading(size):
    m = loaded(size)
    assert (m.value('ROLL'), m.badge(), m.camera.recipe) == (size, size, 'PORTRA')
    assert [r for r in ROWS if m.enabled(r)] == ['IMAGE REVIEW', 'SHOW REMAINING', 'FINISH ROLL', 'CANCEL ROLL']


def test_unknown_choices_are_refused():
    m = menu()
    for row, value in (('SELECT RECIPE', 'X'), ('LOCK RECIPE', 'MAYBE'), ('FINISH ROLL', None), ('ERASE', None)):
        with pytest.raises(Refused):
            m.choose(row, value)


@pytest.mark.parametrize('row,outcome', [('FINISH ROLL', 'FINISHED'), ('CANCEL ROLL', 'INCOMPLETE')])
def test_ending_early_asks_then_keeps_every_photo(row, outcome):
    m = loaded()
    m.camera.shoot('single', [1, 2, 3][:1])
    m.camera.shoot('single', [2])
    photos = list(m.camera.card.photos)
    assert m.choose(row) == 'CONFIRM' and m.loaded
    assert m.choose(row, confirmed=True) == (outcome, 2, 12)
    assert m.camera.card.photos == photos and m.camera.recipe == 'OLD'
    assert m.value('ROLL') == 'OFF' and m.badge() is None


def test_review_changes_during_a_roll_and_survives_a_power_cycle():
    m = loaded()
    assert not m.camera.roll.review_shown()
    m.choose('IMAGE REVIEW', 'ON')
    m.camera.power_cycle()
    assert m.camera.roll.review_shown() and m.value('ROLL') == '12'


def test_remaining_can_be_hidden():
    m = loaded(SHOW_REMAINING='OFF')
    assert m.badge() is None and m.loaded


def test_names_round_trip():
    n = N.Names()
    n.rename(0, 'STREET 400')
    n.rename(6, 'TRI-X')
    back = N.Names.load(n.save())
    assert [back.shown(i) for i in (0, 1, 6)] == ['STREET 400', 'CUSTOM 2', 'TRI-X'] and back.generation == 1
    assert len(n.save()) == N.SIZE


@pytest.mark.parametrize('name', ['lower', 'A' * 16, ' A', 'A ', 'É', 'A/B'])
def test_bad_names_are_refused(name):
    with pytest.raises(ValueError):
        N.Names().rename(0, name)


@pytest.mark.parametrize('damage', [lambda d: b'', lambda d: d[:-1], lambda d: d[:20] + b'Z' + d[21:], lambda d: b'YYYY' + d[4:]])
def test_a_bad_file_shows_stock_names(damage):
    n = N.Names()
    n.rename(0, 'A')
    assert N.Names.load(damage(n.save())).shown(0) == 'CUSTOM 1'


def test_a_later_version_and_one_bad_name():
    import struct
    import zlib
    n = N.Names(['A', 'B', '', '', '', '', ''])
    seal = lambda body: body + struct.pack('<I', zlib.crc32(body))
    data = n.save()[:-4]
    assert N.Names.load(seal(data[:4] + struct.pack('<I', 2) + data[8:])).names == [''] * 7
    assert N.Names.load(seal(data[:12] + b'a' + data[13:])).names[:2] == ['', 'B']


def test_reset_and_copy():
    n = N.Names(['A', '', '', '', '', '', ''])
    n.copy(0, 1)
    assert n.shown(1) == 'CUSTOM 2'
    n.reset(0)
    assert n.shown(0) == 'CUSTOM 1'
