# SPDX-License-Identifier: GPL-2.0-or-later
"""UI 3 / system 1: retained-media restart, bank upload and live film rendering."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from x100t_dev import film_live, stock_film_model as model, two_boot
from x100t_dev.first_start import modes

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
BOOT = REPORTS / 'two-boot-2'
REC = REPORTS / 'rec-film-2/rec-film.json'
LIVE = REPORTS / 'film-live-1/film-live.json'
BANK_BASE = 0xfff19000


def velvia_row():
    return json.loads(REC.read_text())['rows'][-1]


def bank_from(row):
    return {int(item['address'], 16) - BANK_BASE: int(item['value'], 16) for item in row['bank_writes']}


def test_completed_first_start_produces_the_packet_jake_recorded():
    report = json.loads((BOOT / 'two-boot.json').read_text())
    assert report['packet'] == two_boot.JAKE_RECORDED_PACKET and report['matches_recorded']


def test_cancelled_first_start_page_leaves_an_incomplete_packet():
    report = json.loads((REPORTS / 'two-boot-1/two-boot.json').read_text())
    assert report['packet'] != two_boot.JAKE_RECORDED_PACKET
    assert (report['samples'][-1]['ui'], report['samples'][-1]['system']) == (5, 3)


def test_fresh_cold_restart_from_retained_media_reaches_real_rec():
    from x100t_dev.boot_probe import build
    first, profile = build()
    first.close()
    board = two_boot.second_boot(two_boot.JAKE_RECORDED_PACKET, (BOOT / 'nand.bin').read_bytes(), profile)
    board.run(60_000_000)
    state = modes(board)
    assert (state['ui'], state['system']) == (3, 1)
    board.close()


def test_restart_without_the_packet_returns_to_setup():
    from x100t_dev.boot_probe import build
    first, profile = build()
    first.close()
    board = two_boot.second_boot('00000000d00700ff008000040000aafc', (BOOT / 'nand.bin').read_bytes(), profile)
    board.run(60_000_000)
    assert modes(board)['system'] == 3
    board.close()


def test_velvia_is_stored_in_real_rec():
    row = velvia_row()
    assert (row['ui'], row['system'], row['fsim']) == (3, 1, 3)


def test_every_uploaded_word_equals_the_shadow():
    row = velvia_row()
    shadow = {int(key, 16): int(value, 16) for key, value in row['words'].items()}
    bank = bank_from(row)
    assert len(bank) == 85 and all(shadow[offset] == value for offset, value in bank.items())
    assert {item['pc'] for item in row['bank_writes']} == {'0x97e034'}


def test_model_predicts_the_bank_not_just_the_shadow(x100t):
    extracted = model.extract(x100t, REPORTS / 'cfg-defaults-x100t-300M.bin')
    bank = bank_from(velvia_row())
    words = model.film_words(model.select(extracted, 'VELVIA'), extracted['curves'])
    assert {offset: value for offset, value in words.items() if bank.get(offset) != value} == {}


def test_unrendered_scene_ignores_the_film():
    rows = json.loads(REC.read_text())['rows']
    assert rows[0]['main']['sha256'] == rows[-1]['main']['sha256']


def test_bank_words_are_the_latest_bus_write_and_ignore_reads():
    row = lambda address, value, operation: SimpleNamespace(address=BANK_BASE + address, value=value,
                                                            operation=SimpleNamespace(value=operation))
    assert film_live.bank_words([row(4, 1, 'write'), row(4, 2, 'write'), row(8, 9, 'read')]) == {4: 2}


def test_bt601_conversion_keeps_neutral_gray():
    assert film_live.to_rgb(np.array([100]), np.array([0]), np.array([0])).tolist() == [[100, 100, 100]]


def test_live_film_changes_the_video_plane_from_bank_words_alone():
    provia, velvia = json.loads(LIVE.read_text())['rows']
    assert (provia['fsim'], velvia['fsim']) == (0, 3)
    assert provia['main_sha256'] != velvia['main_sha256']
    assert velvia['main_chroma'] > provia['main_chroma']


def test_renderer_output_depends_only_on_words_and_scene():
    bank = bank_from(velvia_row())
    scene = film_live.linear_scene(two_boot.bars(36, 24))
    assert np.array_equal(film_live.render(bank, scene), film_live.render(dict(bank), scene.copy()))
