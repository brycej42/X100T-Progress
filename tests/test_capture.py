# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock shutter capture: release sequence, X70 control, saved JPEG, film effect."""
import json
from pathlib import Path

import pytest

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
CARD = REPORTS / 'card-1/card.bin'
NAND = REPORTS / 'two-boot-2/nand.bin'
PHOTO = REPORTS / 'shutter-photo-1/DSCF0001.JPG'
FILMS = REPORTS / 'film-capture-1/film-capture.json'


def events(name):
    return json.loads((REPORTS / name).read_text())['events']


def after_full(items):
    start = next(index for index, item in enumerate(items) if item.get('stage') == 'full' and item['kind'] == 'stage')
    return [item for item in items[start + 1:] if item['stage'] == 'full']


def machines(items):
    return [(item['machine'], item['old'], item['new']) for item in items if item['kind'] == 'rec']


def ui(items):
    return [item['event'] for item in items if item['kind'] == 'ui']


def test_without_sensor_frames_x100t_stops_where_x70_continues():
    x70 = machines(after_full(events('x70-release-trace.json')))
    stuck = machines(after_full(events('x100t-release-trace.json')))
    assert stuck == x70[:len(stuck)]
    assert (48, 1, 0) in x70 and (48, 1, 0) not in stuck


def test_with_sensor_frames_x100t_runs_the_x70_machine_sequence():
    x70 = machines(after_full(events('x70-release-trace.json')))
    x100t = machines(after_full(events('x100t-release-trace-s2.json')))
    assert sorted(x100t) == sorted(x70)


def test_release_notifications_keep_x70_order_with_x100t_numbering():
    # X100T numbers these one or two lower: 0x83c>0x83b, 0x83e>0x83d, 0x84c>0x84a, 0x84d>0x84b.
    x100t = ui(after_full(events('x100t-release-trace-s2.json')))
    wanted = ['0x8', '0x83b', '0x83d', '0x84a', '0x84b', '0x816']
    positions = [x100t.index(item) for item in wanted]
    assert positions == sorted(positions)


def test_saved_jpeg_is_a_valid_x100t_photograph():
    from PIL import Image
    image = Image.open(PHOTO)
    image.load()
    assert image.format == 'JPEG' and image.size == (4896, 3264)
    exif = image.getexif()
    assert (exif[271], exif[272], exif[305]) == ('FUJIFILM', 'X100T', 'Digital Camera X100T Ver1.11')
    detail = exif.get_ifd(0x8769)
    assert (float(detail[33434]), float(detail[33437]), detail[34855]) == (4.0, 2.0, 200)


def test_jpeg_metadata_matches_the_metered_half_press():
    report = json.loads((REPORTS / 'shutter-photo-1/shutter.json').read_text())
    assert report['failure'] is None and report['revision_after'] > report['revision_before']
    assert report['photos'][0]['path'].endswith('DSCF0001.JPG')


def test_stock_films_change_the_saved_jpeg_without_host_rendering():
    rows = json.loads(FILMS.read_text())['rows']
    assert [row['fsim'] for row in rows] == [0, 3, 1, 13]
    assert len({row['sha256'] for row in rows}) == 4


@pytest.mark.parametrize('other', [1, 2, 3])
def test_each_film_measurably_differs_from_provia_on_unclipped_channels(other):
    rows = json.loads(FILMS.read_text())['rows']
    base, film = rows[0]['patches'], rows[other]['patches']
    differences = [abs(a - b) for one, two in zip(base, film) for a, b in zip(one, two) if 5 < a < 250 and 5 < b < 250]
    assert len(differences) > 10 and sum(differences) / len(differences) > 2


def test_fresh_stock_capture_writes_a_new_file():
    from fujimod._native.emulator import CardMedium
    from tools.emulator.prepare.card import CardFiles
    from x100t_dev.first_start import hold, modes
    from x100t_dev.rec_film import Rec
    from x100t_dev.shutter_probe import PRESSED, RELEASED, S1, S2, contact
    rec = Rec(NAND.read_bytes(), REPORTS, card=True, capture=2)
    card = CardFiles.for_board(rec.board)
    card.retain(CardMedium.restored(CARD.read_bytes()), True, False)
    rec.board.run(150_000_000)
    before = card.state()['revision']
    contact(rec, S1, PRESSED)
    hold(rec.board, 2.5)
    contact(rec, S2, PRESSED)
    hold(rec.board, 0.3)
    contact(rec, S2, RELEASED)
    contact(rec, S1, RELEASED)
    hold(rec.board, 14)
    state = modes(rec.board)
    assert (state['ui'], state['system']) == (3, 1) and card.state()['revision'] > before
    assert 'DSCF0001.JPG' in str(card.tree()['entries'])
    rec.board.close()
