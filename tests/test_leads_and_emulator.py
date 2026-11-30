# SPDX-License-Identifier: GPL-2.0-or-later
"""Prior research leads, and strict emulator behavior from recorded and fresh runs."""
import csv
import json
from pathlib import Path
import struct

import pytest

from x100t_dev import stock_film_model as model
from x100t_dev.stock_image import ROOT

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
SWEEP = REPORTS / 'film-sweep-1/film-sweep.json'
CALLS = ROOT / '.tools/corpus/x100t-111/calls.tsv'
CFG = REPORTS / 'cfg-defaults-x100t-300M.bin'
BANK = range(0xfff19000, 0xfff1a000)


def descriptors(image, address, count):
    return [struct.unpack('<IIHH', image.read(address + 12 * i, 12)) for i in range(count)]


def direct_callers(target):
    with CALLS.open() as file:
        return {row['callsite'] for row in csv.DictReader(file, delimiter='\t')
                if row['target'] == f'{target:08x}' and row['type'] == 'UNCONDITIONAL_CALL'}


def test_copy_function_bodies_are_identical(x70, x100t):
    assert x70.read(0x97a748, 29 * 4) == x100t.read(0x97dff4, 29 * 4)


def test_copy_function_has_thirty_direct_call_sites():
    assert len(direct_callers(0x97dff4)) == 30


def test_descriptor_tables_are_word_identical_and_hold_112_records(x70, x100t):
    assert x70.read(0xb5bfcc, 112 * 12) == x100t.read(0xb5efcc, 112 * 12)
    records = descriptors(x100t, 0xb5efcc, 112)
    assert sum(count for _, _, count, _ in records) == 192
    assert len({destination for destination, _, _, _ in records if destination in BANK}) == 56


def test_dispatchers_load_their_recovered_parameter_buffers(x70, x100t):
    assert x100t.u32(0x10cb070) == 0xe3020734 and x100t.u32(0x10cb074) == 0xe3400153  # 0x01532734
    assert x70.u32(0x10cd8e0) == 0xe3040494 and x70.u32(0x10cd8e4) == 0xe3400152      # 0x01524494, not 0x01520494


def test_kind_translation_is_not_the_film_index_setter(x70, x100t):
    # dev+0xe8 wrapper pairs with X70 scan_set_translated_kind; dev+0x108 is the film index.
    assert x100t.u32(0x10a49ec) == x70.u32(0x10a71c0) == 0xe28000e8
    assert x100t.u32(0x10a4340) == x70.u32(0x10a6b14) == 0xe2800f42


@pytest.fixture(scope='module')
def sweep():
    if not SWEEP.exists():
        pytest.skip('Run x100t_dev.film_sweep first')
    return json.loads(SWEEP.read_text())


def test_sweep_was_strict_and_completed(sweep):
    assert sweep['mode'] == 'strict' and sweep['failure'] is None
    assert [row['fsim'] for row in sweep['rows']] == [0, 3, 1, 13, 12, 11, 7, 9, 8, 10, 5]


def test_every_bank_write_comes_from_the_copy_function(sweep):
    pcs = {pc for row in sweep['rows'] for pc in row.get('bank_write_pcs', [])}
    assert pcs == {'0x97e034'}


def test_the_reported_live_byte_does_not_track_the_film(sweep):
    assert {row['live_byte'] for row in sweep['rows']} == {0}


@pytest.mark.parametrize('fsim', [0, 3, 1, 13, 12, 11, 5])
def test_executed_stock_words_equal_the_offline_model(sweep, x100t, fsim):
    extracted = model.extract(x100t, CFG)
    row = next(item for item in sweep['rows'] if item['fsim'] == fsim)
    executed = {int(key, 16): int(value, 16) for key, value in row['words'].items()}
    predicted = model.film_words(extracted['film_sims'][fsim], extracted['curves'])
    assert {offset: value for offset, value in predicted.items() if executed.get(offset) != value} == {}


@pytest.mark.parametrize('fsim,row0', [(7, 1332), (9, 1096), (8, 1605), (10, 925)])
def test_monochrome_matrices_match_execution(sweep, fsim, row0):
    row = next(item for item in sweep['rows'] if item['fsim'] == fsim)
    assert int(row['words']['0x400'], 16) & 0x1fff == row0


def test_fresh_strict_boot_refuses_the_unmodeled_bus1_mode_at_the_recorded_point():
    from x100t_dev import boot_probe
    board, _ = boot_probe.build()
    with pytest.raises(Exception, match='0xfff85050'):
        while board.instructions < 520_000_000:
            board.run(20_000_000)
    assert board.instructions > 470_000_000


def test_admitting_mode9_moves_the_refusal_to_the_unknown_chip_and_keeps_it():
    from emulator.boards.boot_profile import resolve_boot
    from emulator.browser_factory import make_board
    from tools.bringup.emulator_target import RECIPES
    from tools.emulator.prepare.run_configuration import option_preset
    from x100t_dev.bus1_profile import with_mode9
    recipe = RECIPES['x100t-111']
    options = dict(option_preset(recipe.option_overlay_id, private=recipe.private_options), clock_seconds_2000=0)
    options.pop('secondary_bus_profile', None)
    profile = resolve_boot('x100t-111', configuration_id=recipe.configuration_id, overlays=recipe.overlays)
    board = make_board(firmware_profile=with_mode9(profile), discovery=False, **options)
    with pytest.raises(Exception, match='transmit 0x14'):
        while board.instructions < 520_000_000:
            board.run(20_000_000)
    assert board.inspect_memory(0xcb7df4, 1)[0] == 14  # UI_MODE_POWOFF: this is the shutdown path
