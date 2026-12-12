# SPDX-License-Identifier: GPL-2.0-or-later
"""M73: the firmware's tone-key selection tables against plan-d's key decode (X100T_M73_TONE_TABLE_VARIANTS.md), and
RECIPES opening on the active recipe (X100T_M73_RECIPE_IMPROVEMENTS.md).

The adjustment block is the runtime copy behind 0xBE0748 (pointer 0x42068000, run m73-k-dump2, sha256 pinned below);
the index tables are read from the stock image. Emulator evidence: reports/m73_tools/runs.py (groups dr, iso, films,
raw, q, settings, cursor)."""
import hashlib
import struct
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'src'))
CFG = DEV / 'reports/m73-prov/cfg-42068000.bin'
CFG_SHA = 'f46d3986123a2dd66f7f732eed8a601bb8779a54a2be613e6fa3e3c8b52f4947'
TONE = (DEV / 'mod/x100t_tone.c').read_text().replace('\r\n', '\n')
RECIPES = (DEV / 'mod/x100t_fx_recipes.c').read_text().replace('\r\n', '\n')
ENTRY = (DEV / 'mod/x100t_still_entry.S').read_text().replace('\r\n', '\n')

# Stock's HL / SH input order is +2, +1, 0, -1, -2; plan-d's level index order (ORDER) is 0, -1, -2, +1, +2.
INPUT_LEVELS = (2, 1, 0, -1, -2)
INDEX_LEVELS = (0, -1, -2, 1, 2)
INDEX_OF_INPUT = tuple(INDEX_LEVELS.index(level) for level in INPUT_LEVELS)


@pytest.fixture(scope='module')
def keys():
    from x100t_dev import stock_image
    cfg = CFG.read_bytes()
    assert hashlib.sha256(cfg).hexdigest() == CFG_SHA
    image = stock_image.load('x100t-111')

    def u16(address, n):
        return struct.unpack('<%dH' % n, image.read(address, 2 * n))
    variants = u16(0x1438200, 6 * 80)
    codes = [cfg[i] for i in u16(0x14385cc, 75)]

    def key(m, hl, sh, variant):
        code = codes[(m - 1) * 25 + hl * 5 + sh]
        return cfg[variants[(code - 1) * 6 + variant]]
    modes = [cfg[i] for i in u16(0x1437e08, 20)]
    return key, modes


def test_input_order_maps_to_plan_d_level_index():
    assert INDEX_OF_INPUT == (4, 3, 0, 1, 2)
    assert 'static const unsigned char anchor_index[5] = {0, 2, 1, 0, 3};' in TONE


def test_blocks_1_and_2_are_level_major_with_four_variants(keys):
    key, _ = keys
    for m in (1, 2):
        for hl in range(5):
            for sh in range(5):
                base = (m - 1) * 100 + 20 * INDEX_OF_INPUT[hl] + 4 * INDEX_OF_INPUT[sh]
                got = [key(m, hl, sh, v) for v in range(6)]
                assert got == [base, base + 1, base + 2, base + 3, base + 3, base + 3], (m, hl, sh, got)


def test_block_3_keys_200_to_224_have_no_variant(keys):
    key, _ = keys
    for hl in range(5):
        for sh in range(5):
            want = 200 + 5 * INDEX_OF_INPUT[hl] + INDEX_OF_INPUT[sh]
            assert {key(3, hl, sh, v) for v in range(6)} == {want}


def test_plan_d_decode_matches_the_firmware_layout():
    assert '#define BLOCK_KEYS 100u' in TONE and '#define MIX_KEYS 200u' in TONE and '#define SMALL_KEYS 225u' in TONE
    assert 'dh = step(hl, key % BLOCK_KEYS / 20u, 20);' in TONE and 'ds = step(sh, key % 20u / 4u, 4);' in TONE
    assert 'dh = step(hl, (key - MIX_KEYS) / 5u, 5);' in TONE and 'ds = step(sh, (key - MIX_KEYS) % 5u, 1);' in TONE


def test_mode_rows_select_blocks_1_and_2(keys):
    _, modes = keys
    assert modes[:10] == [1, 1, 1, 1, 2, 2, 2, 2, 1, 1] and modes[10:] == modes[:10]


def test_recipes_value_is_the_active_position_and_nothing_else():
    start = RECIPES.index('unsigned int x100t_fx_action_value(unsigned int setting)')
    body = RECIPES[start:RECIPES.index('\n}\n', start)]
    assert 'if (setting != FX_RECIPE_SETTING || !active_file[0])\n        return 0;' in body
    assert 'if (same_file(active_file, library_files[i]))\n            return i;' in body
    assert body.rstrip().endswith('return 0;')
    for writer in ('active_set', 'storage_', 'fx_settings_changed', 'fx_library_apply', '] =', 'x100t_fx_values'):
        assert writer not in body, writer


def test_translation_asks_for_the_action_value_only_for_action_rows():
    """The cursor of a list comes from stock's setting-to-key translation (x100t_translate_entry). A first attempt
    (plan-e) answered the setting read instead and left the cursor on row 0 (m73-r-*-ok runs, X100T_M73_RECIPE_IMPROVEMENTS.md)."""
    translate = ENTRY[ENTRY.index('x100t_translate_entry:'):]
    translate = translate[:translate.index('1:\n')]
    assert translate.index('cmp r12, #0xfe') < translate.index('bne 2f') < translate.index('bl x100t_fx_action_value')
    assert 'mov r0, r2' in translate and 'push {r4, lr}' in translate and 'pop {r4, pc}' in translate
    read = ENTRY[ENTRY.index('x100t_read_entry:'):]
    assert 'moveq r0, #0            @ M49-M53: the recipe rows have no value' in read[:read.index('1:\n')]
