# SPDX-License-Identifier: GPL-2.0-or-later
"""Native playback, FilmMode metadata and the provisional charge bank, from recorded runs.

Playback needs the local fork's provisional usbcharge bank. Nothing here is a color claim.
"""
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from x100t_dev import film_playback, hook_verify, metadata_audit

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
PLAY, AUDIT = BASE / 'playback', BASE / 'charge-audit'
ADDED = {14: 'f100', 15: 'f101', 16: 'f102', 17: 'f103', 18: 'f104', 19: 'f105'}
STOCK_MODES = {0: 0x0, 3: 0x200, 1: 0x120, 13: 0x600, 12: 0x501, 11: 0x500}


def run(name):
    return json.loads((PLAY / name / 'run.json').read_text())


def audit(name):
    return json.loads((AUDIT / name / 'run.json').read_text())


def frames(name, index):
    return [PLAY / name / f'play-{index:02d}-{suffix}-main.png' for suffix in ('image', 'page0', 'page1', 'page2')]


def patches(path):
    image = np.asarray(Image.open(path).convert('RGB'), float)
    height, width = image.shape[:2]
    rows = []
    for index in range(12):
        x, y = int((index % 4 + 0.5) * width / 4), int((index // 4 + 0.5) * height / 3)
        rows.append(image[y - 15:y + 15, x - 15:x + 15].mean((0, 1)))
    return np.array(rows)


def info_tiles(name):
    template = np.asarray(Image.open(PLAY / 'added/play-00-page1-panel.png').convert('L'), float)[318:365, 60:330]
    tiles = []
    for path in sorted((PLAY / name).glob('play-*-panel.png')):
        grey = np.asarray(Image.open(path).convert('L'), float)
        if abs(grey[318:365, 60:330] - template).mean() < 12:
            tiles.append(grey[322:352, 610:668])
    return tiles


def test_unmodified_board_refuses_on_the_mode_write_for_device_8():
    failure = run('stock')['failure']
    assert 'write4 at 0xfff85050' in failure['message'] and 'PC=0x94ab00' in failure['message']
    assert failure['state']['ui'] == 4
    assert failure['returns'][:4] == ['0x960a50', '0x960e1c', '0x960f78', '0x96087c']


def test_mode_alone_moves_the_refusal_to_address_10():
    assert 'Unknown bus1 transmit 0x14' in run('mode9')['failure']['message']


def test_charge_bank_opens_stock_playback():
    report = run('charge')
    assert report['failure'] is None and report['rows'] == [dict(key='K_PLAY', ui=4, system=1, fsim=0)]


def test_playback_reaches_the_jpeg_decoder_storage_and_display():
    pages = dict(run('watch')['mmio_pages'])
    assert pages['0xfff63000'] > 0 and pages['0xfff50000'] > 0 and pages['0xfff6e000'] > 0


def test_x70_control_is_recorded_as_a_pass():
    record = json.loads((hook_verify.ROOT / 'firmware/x70/1.10/progress/stock/playback-picture.json').read_text())
    assert record['result'] == 'pass'


@pytest.mark.parametrize('name,count', [('added', 6), ('stockfilms', 11)])
def test_files_decode_and_keep_stock_dimensions(name, count):
    report = run(name)
    assert report['failure'] is None and len(report['photos']) == count
    for photo in report['photos']:
        with Image.open(PLAY / name / photo['file']) as image:
            image.load()
            assert image.size == (4896, 3264)


@pytest.mark.parametrize('name,count', [('added', 6), ('stockfilms', 11)])
def test_display_matches_the_jpeg_data(name, count):
    report = run(name)
    for index in range(count):
        wanted = np.array(report['photos'][count - 1 - index]['patches'])
        best = min(float(abs(patches(frame) - wanted).mean()) for frame in frames(name, index))
        assert best < 1.0


@pytest.mark.parametrize('name', ['added', 'stockfilms', 'cold-added-boot', 'cold-added-none', 'cold-stock-boot', 'cold-stock-none'])
def test_playback_returns_to_rec_with_the_same_film(name):
    report = run(name)
    assert report['failure'] is None
    assert report['after_playback']['ui'] == 3 and report['after_playback']['fsim'] == report['before_playback']['fsim']


def test_cold_start_keeps_eterna_through_playback_with_the_adapter():
    assert run('cold-added-boot')['after_playback']['fsim'] == 14
    assert run('cold-added-none')['after_playback']['fsim'] == 0


@pytest.mark.parametrize('first,second', [('cold-added-none', 'cold-added-boot'), ('cold-stock-none', 'cold-stock-boot')])
def test_screens_do_not_depend_on_the_adapter(first, second):
    for left, right in zip(run(first)['screens'], run(second)['screens']):
        assert left['main'] == right['main'] and left['panel'] == right['panel']
        assert [page['panel'] for page in left['pages']] == [page['panel'] for page in right['pages']]


def test_info_page_shows_stock_film_icons_and_blank_for_private_values():
    stock, added = info_tiles('stockfilms'), info_tiles('added')
    assert len(stock) == 11 and len(added) == 6
    assert all(tile.max() - tile.min() > 40 for tile in stock)
    assert all(tile.max() - tile.min() < 10 for tile in added)


def test_film_mode_values_are_private_and_stock_values_are_untouched():
    result = metadata_audit.audit()
    modes = result['film_mode']
    for film, value in ADDED.items():
        assert modes[film][:2] == [3, 1] and modes[film][2] == value[2:] + value[:2]
    for film, value in STOCK_MODES.items():
        assert int.from_bytes(bytes.fromhex(modes[film][2]), 'little') == value
    assert not {int(v, 16) for v in ADDED.values()} & set(STOCK_MODES.values())


def test_added_photos_differ_from_provia_only_in_film_mode_and_a_stock_varying_tag():
    differences = metadata_audit.audit()['differences']
    for film in ADDED:
        assert set(differences[film]) <= {'0x1401', '0x1301'}


def test_no_adapter_fallback_photo_is_honestly_provia():
    data = (BASE / 'persist/none-15/DSCF0001.JPG').read_bytes()
    assert film_playback.film_mode(data)['value'] == '0x0'


def test_charge_traffic_is_the_documented_set():
    report = audit('zero')
    reads = [row['bytes'] for row in report['playback_transfers'] if row['direction'] == 'write']
    assert ['0x2'] in reads and ['0x5'] in reads and ['0x13'] in reads
    shutdown = [row['bytes'] for row in report['shutdown_transfers']]
    assert ['0xc'] in shutdown and ['0xc', '0x10'] in shutdown


@pytest.mark.parametrize('name', ['zero', 'reg2-f0', 'reg2-7-reg13-1', 'reg0c-ff'])
def test_playback_and_shutdown_survive_other_register_values(name):
    report = audit(name)
    assert report['failure'] is None and report['playback']['ui'] == 4 and report['after_playback']['ui'] == 3
    assert report['halt']['kind'] == 'supply-off'


def test_register_values_change_only_the_battery_icon_area():
    first = np.asarray(Image.open(AUDIT / 'zero/play-panel.png').convert('RGB'), int)
    second = np.asarray(Image.open(AUDIT / 'reg2-7-reg13-1/play-panel.png').convert('RGB'), int)
    y, x = np.where(abs(first - second).sum(2) > 0)
    assert (x.min(), x.max(), y.min(), y.max()) == (645, 674, 453, 466)


def test_a_charge_value_changes_stock_control_flow():
    writes = [row['bytes'] for row in audit('reg2-f0')['playback_transfers'] if row['direction'] == 'write']
    assert any(row[:1] == ['0x7'] for row in writes)
    zero = [row['bytes'] for row in audit('zero')['playback_transfers'] if row['direction'] == 'write']
    assert not any(row[:1] == ['0x7'] for row in zero)
