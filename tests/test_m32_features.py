# SPDX-License-Identifier: GPL-2.0-or-later
"""M32 Gate 6 (host tier): recipe-EXIF metadata-only change and hide-films ID rules, on a real emulator JPEG
(m29-hb-cc-c4). No camera; nothing here is a firmware change."""
import io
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
RECIPE = E.Recipe(name='C4 chrome', film_simulation='Classic Chrome', dynamic_range='DR200', iso=800)


def tiff(data):
    at, length = X._app1(data)
    t = data[at + 10:at + 2 + length]
    return t, ('<' if t[:2] == b'II' else '>')


def ifd_values(data):
    """{(ifd, tag): value bytes} for IFD0, the Exif IFD and IFD1, values dereferenced (offset-independent)."""
    t, e = tiff(data)
    out = {}

    def read(off, name):
        n, ents = X._ifd_entries(t, e, off)
        for tag, typ, count, value in ents:
            size = X.TYPE_SIZES.get(typ, 1) * count
            raw = value[:size] if size <= 4 else t[struct.unpack(e + 'I', value)[0]:][:size]
            if tag in X.POINTER_TAGS or tag == X.THUMBNAIL_OFFSET:
                raw = b'<offset>'
            out[(name, tag)] = (typ, count, bytes(raw))
        return ents, struct.unpack(e + 'I', t[off + 2 + 12 * n:off + 6 + 12 * n])[0]
    ifd0 = struct.unpack(e + 'I', t[4:8])[0]
    ents, nxt = read(ifd0, 'ifd0')
    exif = [struct.unpack(e + 'I', v)[0] for tag, _, _, v in ents if tag == 0x8769][0]
    read(exif, 'exif')
    read(nxt, 'ifd1')
    return out


@pytest.fixture(scope='module')
def pair():
    data = SHOT.read_bytes()
    return data, X.tag_shot(data, RECIPE)


def test_decoded_pixels_are_identical(pair):
    from PIL import Image
    a, b = (Image.open(io.BytesIO(d)) for d in pair)
    assert a.size == b.size == (4896, 3264)
    assert a.tobytes() == b.tobytes()


def test_only_image_description_differs(pair):
    before, after = (ifd_values(d) for d in pair)
    added = set(after) - set(before)
    assert added == {('ifd0', X.IMAGE_DESCRIPTION)}
    assert set(before) <= set(after) and all(before[k] == after[k] for k in before)


def test_timestamps_and_makernote_unchanged(pair):
    before, after = (ifd_values(d) for d in pair)
    for key in (('ifd0', 0x0132), ('exif', 0x9003), ('exif', 0x9004), ('exif', 0x927C)):
        assert key in before and before[key] == after[key]


def test_tagging_twice_gives_identical_bytes(pair):
    _, once = pair
    assert X.tag_shot(once, RECIPE) == once


def test_segment_stays_within_the_limit(pair):
    _, after = pair
    at, length = X._app1(after)
    assert length <= 0xFFFF and after[at + 2 + length:at + 4 + length][:1] == b'\xff'


@pytest.mark.parametrize('n,ok', [(54, True), (55, False), (60, False)])
def test_54_ascii_characters_fit(n, ok):
    data = SHOT.read_bytes()
    if ok:
        assert X.description(X.insert_description(data, 'R' * n)) == 'R' * n
    else:
        with pytest.raises(X.ExifError):
            X.insert_description(data, 'R' * n)


@pytest.fixture
def card(tmp_path):
    base = json.loads((DEV / 'reports/native-recipes/base1.json').read_text())
    for path, text in base.items():
        f = tmp_path / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    return tmp_path


def test_page_ids_are_exact_ints_within_0_to_215(card):
    page = HideFilmsPage(card)
    ids = page.ids()
    assert all(type(i) is int and (0 <= i <= 23 or 200 <= i <= 215) for i in ids)
    for bad in (216, -1, 23.0, True, '5', None, 24, 199):
        with pytest.raises(PageError):
            page.set_hidden(bad, True)


def test_toggle_writes_films_hidden(card):
    page = HideFilmsPage(card)
    page.toggle(13)
    page.toggle(200)
    page.save()
    assert json.loads((card / 'FUJIMOD/SETTINGS.JSN').read_text())['films']['hidden'] == [13, 200]
    page = HideFilmsPage(card)
    page.toggle(13)
    page.save()
    assert json.loads((card / 'FUJIMOD/SETTINGS.JSN').read_text())['films']['hidden'] == [200]


def test_m32_tracker_changes_no_status():
    a = json.loads((DEV / 'reports/m31-prov/fujimod_tracker_m31.json').read_text())
    b = json.loads((DEV / 'reports/m32-prov/fujimod_tracker_m32.json').read_text())
    assert {r['stable_id']: r['status'] for r in a['records']} == {r['stable_id']: r['status'] for r in b['records']}
    cur = {r['original_text']: r['status'] for r in b['records'] if r['category'] == 'fujimod_feature'
           and r['source_snapshot'] != 'legacy-x70-71'}
    assert cur['hide-films'] == 'EMULATOR_ONLY' and cur['recipe-exif'] == 'NOT_IMPLEMENTED'
    assert b['m32_status_changes'] == 0
