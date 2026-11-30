# SPDX-License-Identifier: GPL-2.0-or-later
"""M31 Gate 6: hide-films page and recipe-EXIF refinements (host tier). The JPEG is a real emulator shot
(m29-hb-cc-c4). Exif APP1 = 65,468 bytes, so 67 bytes of growth fit: a 12-byte IFD entry plus 54 characters and the NUL.
No camera; nothing here is a firmware change."""
import json
import struct
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import recipe_editor as E, recipe_exif as X  # noqa: E402
from x100t_dev.hide_films_page import HideFilmsPage, PageError  # noqa: E402

SHOT = DEV / 'reports/custom-run/m29-hb-cc-c4/DSCF0001.JPG'


@pytest.fixture
def card(tmp_path):
    base = json.loads((DEV / 'reports/native-recipes/base1.json').read_text())
    for path, text in base.items():
        f = tmp_path / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    return tmp_path


# ---------------- hide films: invalid IDs ----------------
@pytest.mark.parametrize('bad', [-1, 24, 199, 216, 999, '13', 13.0, None])
def test_invalid_film_ids_are_refused(card, bad):
    page = HideFilmsPage(card)
    with pytest.raises(PageError, match='not on this page'):
        page.set_hidden(bad, True)
    assert page.hidden == set()


def test_bool_and_float_equal_to_valid_ids_are_refused(card):
    """M31 defect: True == 1 and 13.0 == 13, so membership alone accepted them."""
    page = HideFilmsPage(card)
    assert 1 in page.ids() and 13 in page.ids()
    for bad in (True, False, 13.0, 1.0):
        with pytest.raises(PageError, match='not on this page'):
            page.set_hidden(bad, True)
    assert page.hidden == set()


def test_invalid_ids_already_in_settings_are_dropped_on_save(card):
    s = card / 'FUJIMOD/SETTINGS.JSN'
    data = json.loads(s.read_text())
    data['films'] = {'hidden': [3, -1, 99, 'x', True, 3.5]}
    s.write_text(json.dumps(data))
    page = HideFilmsPage(card)
    assert page.hidden == {3, -1, 99}            # ints are read; bools, strings and floats are not
    page.save()
    assert json.loads(s.read_text())['films']['hidden'] == [3]   # only IDs on the page are written


def test_unknown_card_film_numbers_are_not_rows(card):
    films = card / 'FUJIMOD/FILMS'
    films.mkdir(parents=True, exist_ok=True)
    before = [i for i, _ in HideFilmsPage(card).card_rows()]
    assert 207 not in before
    for name in ('199X.JSN', '216X.JSN', '2AB.JSN', '205X.TXT', '207CHROME.JSN'):
        (films / name).write_text('{}')
    assert [i for i, _ in HideFilmsPage(card).card_rows()] == sorted(before + [207])


def test_the_last_shown_film_cannot_be_hidden(card):
    page = HideFilmsPage(card)
    ids = page.ids()
    for i in ids[:-1]:
        page.set_hidden(i, True)
    with pytest.raises(PageError, match='last shown'):
        page.set_hidden(ids[-1], True)


def test_invalid_settings_json_is_refused_not_overwritten(card):
    s = card / 'FUJIMOD/SETTINGS.JSN'
    s.write_text('{not json')
    with pytest.raises(PageError, match='not valid JSON'):
        HideFilmsPage(card)
    assert s.read_text() == '{not json'


def test_save_twice_is_byte_identical(card):
    page = HideFilmsPage(card)
    page.set_hidden(5, True)
    first = page.save().read_bytes()
    assert HideFilmsPage(card).save().read_bytes() == first


# ---------------- recipe EXIF: segment limit ----------------
def test_room_is_54_characters_on_the_reference_shot():
    data = SHOT.read_bytes()
    assert X._app1(data) == (2, 65468) and X.room_for_text(data) == 54


def test_exactly_full_segment_is_accepted():
    data = SHOT.read_bytes()
    out = X.insert_description(data, 'A' * 54)
    assert struct.unpack('>H', out[4:6])[0] == 0xFFFF and X.description(out) == 'A' * 54


def test_68_bytes_of_growth_is_refused():
    data = SHOT.read_bytes()             # 55 characters + NUL + 12-byte entry = 68 bytes against 67 of room
    with pytest.raises(X.ExifError, match='exceed 64 KiB'):
        X.insert_description(data, 'A' * 55)


def test_long_recipe_name_is_shortened_to_fit():
    data = SHOT.read_bytes()
    r = E.Recipe(name='N' * 25, film_simulation='Classic Chrome', iso=3200, white_balance='Kelvin', wb_kelvin=10000)
    out = X.tag_shot(data, r)
    text = X.description(out)
    assert len(text) <= 54 and text.startswith('FM:N') and text.endswith('ISO3200')


# ---------------- recipe EXIF: refusals and preservation ----------------
def test_not_a_jpeg_and_no_exif_are_refused():
    with pytest.raises(X.ExifError, match='not a JPEG'):
        X.tag_shot(b'PK\x03\x04', E.Recipe(name='a'))
    with pytest.raises(X.ExifError, match='no Exif'):
        X.tag_shot(b'\xff\xd8\xff\xdb\x00\x04\x00\x00\xff\xda', E.Recipe(name='a'))


def test_non_ascii_text_is_refused():
    with pytest.raises(X.ExifError, match='ASCII'):
        X.insert_description(SHOT.read_bytes(), 'Velvia é')


def test_invalid_recipe_is_refused_before_any_write():
    with pytest.raises(E.RecipeError):
        X.tag_shot(SHOT.read_bytes(), E.Recipe(name='a', film_simulation='Kodachrome'))


def test_stock_shot_is_returned_unchanged():
    data = SHOT.read_bytes()
    assert X.tag_shot(data, None) is data


def test_bytes_after_the_exif_segment_are_unchanged():
    data = SHOT.read_bytes()
    out = X.tag_shot(data, E.Recipe(name='C4', film_simulation='Classic Chrome'))
    at, length = X._app1(data)
    grow = len(out) - len(data)
    assert out[:at] == data[:at] and out[at + 2 + length + grow:] == data[at + 2 + length:]


def test_ifd0_tags_stay_sorted():
    out = X.tag_shot(SHOT.read_bytes(), E.Recipe(name='C4'))
    at, length = X._app1(out)
    t = out[at + 10:at + 2 + length]
    tags = [tag for tag, *_ in X._ifd_entries(t, '<' if t[:2] == b'II' else '>', struct.unpack('<I' if t[:2] == b'II' else '>I', t[4:8])[0])[1]]
    assert tags == sorted(tags) and X.IMAGE_DESCRIPTION in tags


def test_write_tagged_refuses_in_place_and_overwrite(tmp_path):
    src = tmp_path / 'DSCF0001.JPG'
    src.write_bytes(SHOT.read_bytes())
    with pytest.raises(X.ExifError, match='in place'):
        X.write_tagged(src, src, E.Recipe(name='a'))
    dst = tmp_path / 'out.jpg'
    dst.write_bytes(b'keep')
    with pytest.raises(X.ExifError, match='overwrite'):
        X.write_tagged(src, dst, E.Recipe(name='a'))
    assert dst.read_bytes() == b'keep' and src.read_bytes() == SHOT.read_bytes()
