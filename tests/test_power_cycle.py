# SPDX-License-Identifier: GPL-2.0-or-later
"""Clean shutdown, cold start and stored film values, from recorded separate-process runs.

Those runs use the local fork with X70's usbcharge contract at bus 1 address 10. Its zero
register defaults are unmeasured on X100T. Nothing here is camera evidence.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from x100t_dev import film_processing_compare as compare
from x100t_dev import hook_verify, stock_image

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
SHUTDOWN, PERSIST = BASE / 'shutdown', BASE / 'persist'
CAPTURE_ALL, SWEEP = BASE / 'film-capture-all', BASE / 'rec-sweep-1/rec-sweep.json'
PROVIA_PATCH = [59.24, 3.25, 10.46]
ETERNA_PATCH = [54.63, 23.63, 28.63]
ORIGINAL_NAND = '40f6548b53bef19c3326903fcb5dc77201369952b1e0fc2c04c5cc9ca628e922'
ORIGINAL_CARD = 'e674a418fb9ea6909c267a283a3db5e07e76ba45cdd72dfde674836784899cc3'


def stop(name):
    return json.loads((SHUTDOWN / name / 'shutdown.json').read_text())


def boot(name):
    return json.loads((PERSIST / name / 'start.json').read_text())


def storage():
    return json.loads((PERSIST / 'storage-location.json').read_text())['media']


def pixels(path):
    return np.asarray(Image.open(path).convert('RGB'))


def test_original_evidence_is_unchanged():
    assert hashlib.sha256((BASE / 'two-boot-2/nand.bin').read_bytes()).hexdigest() == ORIGINAL_NAND
    assert hashlib.sha256((BASE / 'card-1/card.bin').read_bytes()).hexdigest() == ORIGINAL_CARD


def test_power_off_routine_matches_x70_word_for_word():
    x, s = stock_image.load('x100t-111'), stock_image.load('x70-110')
    first, second = hook_verify.body(s, 0x11e377c), hook_verify.body(x, 0x11de6b0)
    assert len(first) == len(second) == 64
    assert all(hook_verify.normalize(a) == hook_verify.normalize(b) for a, b in zip(first, second))
    assert x.u32(0x11de77c) == 0xeafffffe


def test_refusal_without_the_charge_contract_is_the_address_10_write():
    report = json.loads((SHUTDOWN / 'auto3/run.json').read_text())
    assert 'Unknown bus1 transmit 0x14' in report['failure'] and report['final']['ui'] == 14
    returns = [row[1] for row in report['stack_returns']]
    assert returns[0] == '0x960940' and '0x961060' in returns and '0x11df610' in returns


@pytest.mark.parametrize('name', ['eterna', 'velvia', 'film-15', 'film-16', 'film-17', 'film-18', 'film-19',
                                  'film-20', 'film-21', 'later-save'])
def test_stock_shutdown_passes_powoff_and_releases_the_power_hold(name):
    report = stop(name)
    assert report['failure'] is None and report['final']['ui'] == 14 and report['nand_busy'] is False
    halt = report['halt']
    assert (halt['kind'] == 'supply-off' and 'FFF88084 bit 0 released' in halt['message']
            or halt['kind'] == 'stock-halt' and '0x11de77c' in halt['pcs'])


@pytest.mark.parametrize('name,value', [('eterna', 14), ('velvia', 3), ('film-15', 15), ('film-16', 16),
                                        ('film-17', 17), ('film-18', 18), ('film-19', 19), ('film-20', 20),
                                        ('film-21', 21), ('later-save', 14)])
def test_film_value_is_on_nand(name, value):
    assert ['0x6f411eb', value] in storage()[name]


def test_stock_film_survives_a_cold_start_in_a_new_process():
    report = boot('velvia-none')
    assert report['failure'] is None
    assert [report[key]['fsim'] for key in ('after_boot', 'after_menu', 'after_photo')] == [3, 3, 3]


@pytest.mark.parametrize('name', ['eterna-none', 'none-15', 'none-16', 'none-17', 'none-18', 'none-19', 'none-20', 'none-21'])
def test_missing_adapter_falls_back_to_provia_without_refusal(name):
    report = boot(name)
    assert report['failure'] is None
    assert [report[key]['fsim'] for key in ('after_boot', 'after_menu', 'after_photo')] == [0, 0, 0]
    assert report['photos'][-1]['patches'][0] == PROVIA_PATCH
    assert (report['after_boot']['ui'], report['after_boot']['system']) == (3, 1)


def test_missing_adapter_session_does_not_erase_the_stored_film():
    report = boot('later-boot')
    assert report['after_boot']['fsim'] == 14 and report['photos'][-1]['patches'][0] == ETERNA_PATCH


def test_adapter_at_rec_is_too_late_for_boot_but_recovers_after_menu():
    report = boot('eterna-rec')
    assert report['after_boot']['fsim'] == 0 and report['after_menu']['fsim'] == 14


def test_boot_adapter_restores_eterna_with_no_menu_use():
    report = boot('boot2-eterna')
    assert report['failure'] is None and report['after_boot']['fsim'] == 14
    assert report['adapter']['trigger'] == 0xffffffff
    words = compare.words(report['words'])
    assert all(words[key] == value for key, value in compare.predicted(compare.profiles()[14]).items())
    assert report['photos'][-1]['patches'][0] == ETERNA_PATCH


@pytest.mark.parametrize('film', range(15, 20))
def test_boot_adapter_restores_every_added_film(film):
    report = boot(f'boot-{film}')
    assert report['after_boot']['fsim'] == film
    words = compare.words(report['words'])
    assert all(words[key] == value for key, value in compare.predicted(compare.profiles()[film]).items())


def test_boot_stages_start_with_the_first_unit():
    stages = boot('boot2-eterna')['boot_stages']
    assert stages['first_unit'] < 1_000_000 < stages['text'] <= stages['complete']


def test_boot_adapter_leaves_stored_stock_film_and_original_media_alone():
    for adapted, stock in (('boot2-velvia', 'velvia-none'), ('boot2-original', 'none-original')):
        first, second = boot(adapted), boot(stock)
        assert first['after_boot']['fsim'] == second['after_boot']['fsim']
        assert first['words'] == second['words']
        assert first['photos'][-1]['patches'] == second['photos'][-1]['patches']
        assert sum(first['adapter']['recipe_hits'].values()) == 0


def test_all_stock_films_identical_with_boot_adapter():
    recorded = json.loads((PERSIST / 'boot-regression/regression.json').read_text())
    captures = json.loads((CAPTURE_ALL / 'film-capture.json').read_text())['rows']
    sweep = json.loads(SWEEP.read_text())['rows']
    assert len(recorded['rows']) == 11 and sum(recorded['adapter']['recipe_hits'].values()) == 0
    for row, capture, swept in zip(recorded['rows'], captures, sweep):
        assert row['words'] == swept['words'] and row['uploaded'] == swept['uploaded']
        assert np.array_equal(pixels(PERSIST / 'boot-regression' / row['file']), pixels(CAPTURE_ALL / capture['file']))


@pytest.mark.parametrize('changes,present,restored', [(1, False, 0), (2, False, 0), (3, True, 0), (4, True, 14)])
def test_interrupted_save_keeps_the_previous_setting_until_it_commits(changes, present, restored):
    rows = storage()[f'interrupt-{changes}']
    assert (['0x6f411eb', 14] in rows) is present
    name = f'int{changes}-boot' if changes != 1 else 'int1-boot'
    report = boot(name)
    assert report['failure'] is None and report['after_boot']['fsim'] == restored
