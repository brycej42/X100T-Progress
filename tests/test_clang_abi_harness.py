# SPDX-License-Identifier: GPL-2.0-or-later
"""Isolated ARM execution of the Clang-built adapter through Jake's firmware harness.

This is a harness test, not firmware execution: stock callees are explicit stubs and
the scan context is a fixture. It checks calling convention and data layout.
"""
import json
import struct

import pytest

from emulator.boards.boot_profile import resolve_boot
from tools.emulator.prepare.harness import FirmwareHarness

from x100t_dev import boot_probe
from x100t_dev.film_processing_mod import BUILD, GENERATED, REGION, stock_addresses

SAVED = {f'r{i}': 0x11110000 + i for i in range(4, 11)}
ETERNA = 14


@pytest.fixture(scope='module')
def built():
    manifest = json.loads((BUILD / 'manifest.json').read_text())
    return manifest, {k: int(v, 0) for k, v in manifest['symbols'].items()}


@pytest.fixture(scope='module')
def eterna():
    # M52 correction: the profile the build actually used (film_processing_mod.recipes_source); since M52 ETERNA is carried
    # relative to PROVIA (film_transfer.py), so it no longer equals the generated X100VI row. Same checks, same build.
    from x100t_dev import film_processing_mod
    return film_processing_mod.recipes_source()[1][0]


def make_harness(state=None):
    recipe = boot_probe.RECIPES[boot_probe.FIRMWARE]
    profile = resolve_boot(boot_probe.FIRMWARE, configuration_id=recipe.configuration_id, overlays=recipe.overlays,
                           private_overlays=recipe.private_overlays)
    data = bytearray((BUILD / 'emulated-ram-region.bin').read_bytes())
    if state:
        data[4:12] = struct.pack('<2I', *state)
    return FirmwareHarness(profile=profile, sections=('stream-0016025c', 'stream-0032025c'), ram_fixture=(),
                           payloads=((REGION, bytes(data)),))


@pytest.fixture()
def harness():
    item = make_harness()
    yield item
    item.board.close()


@pytest.fixture()
def selected():
    item = make_harness((3, ETERNA))
    yield item
    item.board.close()


def context(harness, film=ETERNA):
    dev = harness.alloc(0x200)
    harness.write(dev + 0x104, struct.pack('<I', 1))
    harness.write(dev + 0x114, struct.pack('<I', film))
    return dev


def call(harness, entry, args, stack_args=()):
    result = harness.call(entry, args, registers=dict(SAVED), max_instructions=5000)
    assert result['returned'], result
    return result


def stub(harness, name, calls, effect=None):
    def handler(caller):
        calls.append(dict(args=[caller.arg(i) for i in range(5)], sp=caller.reg('sp'),
                          saved=[caller.reg(f'r{i}') for i in range(4, 11)]))
        if effect:
            effect(caller)
        return 0
    harness.stub(stock_addresses()[name], handler, label='ABI fixture ' + name)


def test_matrix_recipe_writes_nine_doublewords(harness, built, eterna):
    _, symbols = built
    out = harness.alloc(72)
    call(harness, symbols['film_matrix_lookup'], (out, 0, context(harness)))
    values = struct.unpack('<9Q', harness.read(out, 72))
    assert values == tuple(value & 0xffff for value in eterna['matrix'])


def test_chroma_recipe_writes_four_doublewords(harness, built, eterna):
    _, symbols = built
    out = harness.alloc(32)
    call(harness, symbols['film_chroma_lookup'], (out, 0, context(harness)))
    assert struct.unpack('<4Q', harness.read(out, 32)) == tuple(value & 0xffff for value in eterna['chroma'])


def test_stock_film_passes_arguments_through(harness, built):
    _, symbols = built
    calls, out = [], harness.alloc(72)
    stub(harness, 'scan_compute_configuration_words', calls)
    call(harness, symbols['film_matrix_lookup'], (out, 7, context(harness, 3)))
    assert calls[0]['args'][:2] == [out, 7]


def test_tone_forwards_fifth_argument_and_keeps_stack_aligned(harness, built, eterna):
    _, symbols = built
    calls = []
    stub(harness, 'scan_compute_blended_curve', calls)
    dev = context(harness)
    segments, points, first, second = (harness.alloc(64) for _ in range(4))
    result = harness.call(symbols['film_tone'], (dev, segments, points, first, second), registers=dict(SAVED),
                          max_instructions=5000)
    assert result['returned']
    assert calls[0]['args'] == [dev, segments, points, first, second]
    assert calls[0]['sp'] % 8 == 0
    assert list(harness.read(segments, 9)) == eterna['segments']
    assert list(struct.unpack('<28H', harness.read(points, 56))) == eterna['points']


def test_luma_bands_use_stock_offsets(harness, built, eterna):
    _, symbols = built
    calls, out = [], harness.alloc(0x80)
    stub(harness, 'scan_compute_paired_coefficients', calls)
    call(harness, symbols['film_luma_bands'], (context(harness), out))
    raw = harness.read(out, 0x80)
    assert list(raw[0x5c:0x60]) == eterna['bounds']
    pairs = [struct.unpack_from('<hH', raw, 0x60 + 4 * i) for i in range(5)]
    assert [p[0] for p in pairs] == eterna['corrections'] and [p[1] for p in pairs] == eterna['gains']


def test_neutral_gain_is_unity_for_all_22_values(harness, built):
    _, symbols = built
    out = harness.alloc(44)
    call(harness, symbols['film_export_value'], (context(harness, 19), out))
    assert struct.unpack('<22H', harness.read(out, 44)) == (512,) * 22


def test_translate_routes_added_and_stock_values(selected, built):
    _, symbols = built
    harness = selected
    dev = harness.alloc(0x200)
    call(harness, symbols['film_translate'], (dev + 0x108, 3))
    assert struct.unpack('<I', harness.read(dev + 0x108, 4))[0] == 0
    assert struct.unpack('<I', harness.read(dev + 0x114, 4))[0] == ETERNA
    calls = []
    stub(harness, 'scan_translate_option_group', calls)
    call(harness, symbols['film_translate'], (dev + 0x108, 1))
    assert calls[0]['args'][:2] == [dev + 0x108, 1]


def test_callee_saved_registers_survive_every_entry(harness, built):
    _, symbols = built
    for name, stock in (('film_matrix_lookup', 'scan_compute_configuration_words'),
                        ('film_chroma_lookup', 'scan_compute_four_key_values')):
        calls, out = [], harness.alloc(72)
        stub(harness, stock, calls)
        result = harness.call(symbols[name], (out, 0, context(harness, 3)), registers=dict(SAVED),
                              max_instructions=5000)
        assert result['returned']
        final = result['registers']
        assert all(final[key] == value for key, value in SAVED.items())


def test_gain_b_recipe_branch_through_the_stock_serializer(built):
    """Real stock scan_serialize_configuration48 reaches the hook at +0x14c with a fixture context.

    Harness only. No observed run reaches this branch with a film selected. option_144 == 5
    gives export mode 2, which is the stock path to this site.
    """
    manifest, symbols = built
    from x100t_dev.film_processing_mod import branch, sites
    table = {name: (site, target) for name, site, target in sites()}
    site, target = table['gain_b']
    recipe = boot_probe.RECIPES[boot_probe.FIRMWARE]
    profile = resolve_boot(boot_probe.FIRMWARE, configuration_id=recipe.configuration_id, overlays=recipe.overlays,
                           private_overlays=recipe.private_overlays)
    data = bytearray((BUILD / 'emulated-ram-region.bin').read_bytes())
    state = int(manifest['state'], 0) - REGION
    data[state + 16:state + 64] = struct.pack('<12I', *[entry[1] + 4 for entry in sites()])
    harness = FirmwareHarness(profile=profile, sections=('stream-0016025c', 'stream-0032025c'), ram_fixture=(),
                              payloads=((REGION, bytes(data)),),
                              patches=((site, struct.pack('<I', branch(site, symbols[target]))),))
    try:
        harness.stub(0x947ad0, lambda caller: 0, label='read_cfgdata_byte fixture')
        dev = harness.alloc(0x300)
        harness.write(dev + 0x104, struct.pack('<I', 1))
        harness.write(dev + 0x114, struct.pack('<I', 19))
        harness.write(dev + 0x144, struct.pack('<I', 5))
        out = harness.alloc(64)
        result = harness.call(0x109c594, (dev, out), max_instructions=200000)
        assert result['returned'], result['failure']
        raw = struct.unpack('<40I', harness.read(int(manifest['state'], 0) + 16, 160))
        calls, hits = raw[12:24], raw[24:36]
        assert calls[6] == 1 and hits[6] == 1
        assert calls[5] == 0
    finally:
        harness.board.close()
