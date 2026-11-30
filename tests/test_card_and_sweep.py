# SPDX-License-Identifier: GPL-2.0-or-later
"""Stock-formatted card, all films in UI 3 / system 1, and the shutter frontier."""
import json
from pathlib import Path

import pytest

from x100t_dev import stock_film_model as model

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
CARD = REPORTS / 'card-1'
ORDER = [0, 3, 1, 13, 12, 11, 7, 9, 8, 10, 5]
COLOR = [0, 3, 1, 13, 12, 11, 5]


def sweep():
    return json.loads((REPORTS / 'rec-sweep-1/rec-sweep.json').read_text())


def words(row, key):
    return {int(offset, 16): int(value, 16) for offset, value in row[key].items()}


def test_stock_format_wrote_the_card_without_faults():
    report = json.loads((CARD / 'card-format.json').read_text())
    assert report['failure'] is None
    assert report['initial']['revision'] == 0 and report['final']['revision'] > 0
    assert report['final']['data_faults'] == [] and not report['final']['busy']
    assert (report['end']['ui'], report['end']['system']) == (3, 1)


def test_every_film_was_selected_in_real_rec():
    report = sweep()
    assert report['failure'] is None
    assert [row['fsim'] for row in report['rows']] == ORDER
    assert {(row['ui'], row['system']) for row in report['rows']} == {(3, 1)}


def test_every_upload_equals_the_shadow_and_has_one_writer():
    for row in sweep()['rows'][1:]:
        shadow, bank = words(row, 'words'), words(row, 'uploaded')
        assert len(bank) >= 85 and all(shadow[offset] == value for offset, value in bank.items())
        assert row['upload_pcs'] == ['0x97e034']


@pytest.mark.parametrize('fsim', COLOR)
def test_model_equals_real_rec_shadow(x100t, fsim):
    extracted = model.extract(x100t, REPORTS / 'cfg-defaults-x100t-300M.bin')
    row = next(item for item in sweep()['rows'] if item['fsim'] == fsim)
    shadow = words(row, 'words')
    predicted = model.film_words(extracted['film_sims'][fsim], extracted['curves'])
    assert {offset: value for offset, value in predicted.items() if shadow.get(offset) != value} == {}


def test_emulated_video_plane_ignores_every_film_without_host_rendering():
    assert len({row['main']['sha256'] for row in sweep()['rows']}) == 1


def test_fresh_boot_restores_the_stock_card():
    from fujimod._native.emulator import CardMedium
    from tools.emulator.prepare.card import CardFiles
    from x100t_dev.first_start import modes
    from x100t_dev.rec_film import Rec
    rec = Rec((REPORTS / 'two-boot-2/nand.bin').read_bytes(), REPORTS, card=True)
    card = CardFiles.for_board(rec.board)
    card.retain(CardMedium.restored((CARD / 'card.bin').read_bytes()), True, False)
    rec.board.run(60_000_000)
    state = modes(rec.board)
    assert (state['ui'], state['system']) == (3, 1) and card.state()['present']
    rec.board.close()


def test_without_sensor_frames_a_full_press_writes_nothing():
    """Recorded on the unmodified graph; test_capture.py covers the capture profile."""
    report = json.loads((REPORTS / 'shutter-1/shutter.json').read_text())
    assert report['failure'] is None
    assert report['revision_after'] == report['revision_before'] and report['entries'] == '[]'
