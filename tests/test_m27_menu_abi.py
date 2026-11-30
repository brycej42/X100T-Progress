# SPDX-License-Identifier: GPL-2.0-or-later
"""M27: the X100T 1.11 stock menu node and cursor ABI, derived independently from firmware instructions.

Compares the derivation (src/x100t_dev/menu_abi.py) with
  * upstream's claims: a private upstream change (draft, head <private rev>), header node-x100t/x70_menu_abi.h;
  * the facts our emulator harness already uses (Jake's checkout firmware/x100t/1.11/facts.json, read only);
  * our own film menu constants (src/x100t_dev/film_menu.py).
Adversarial: mutated firmware words make the derivation refuse instead of producing plausible wrong values.
Static evidence only; no camera."""
import json
from pathlib import Path

import pytest

from x100t_dev import film_menu, menu_abi as M, stock_image

FACTS = Path(r'<PRIVATE_CHECKOUT>\firmware\x100t\1.11\facts.json')
UPSTREAM_1037 = dict(node_bytes=0x2c, cursor_roots=182, cursor_active=0x1350, cursor_bytes=0x1354, children=0x20,
                     value_1364=0x134c)        # recorded from a private upstream change's header and description at <private rev>


@pytest.fixture(scope='module')
def img():
    return M.Image(stock_image.load(M.FIRMWARE).regions)


@pytest.fixture(scope='module')
def abi(img):
    return M.derive(img)


def test_derivation_matches_upstream_1037(abi):
    assert abi['cursor_bytes'] == UPSTREAM_1037['cursor_bytes']
    assert abi['root_count'] == UPSTREAM_1037['cursor_roots']
    assert abi['active_offset'] == UPSTREAM_1037['cursor_active']
    assert abi['child_offset'] == UPSTREAM_1037['children']
    assert UPSTREAM_1037['value_1364'] in abi['getter_offsets']
    assert abi['child_offset'] + 4 <= UPSTREAM_1037['node_bytes'] <= abi['node_size_upper_bound']
    assert (abi['size_site'], abi['span_site'], abi['child_site']) == (0x8a1128, 0x8a1134, 0x8a1144)   # a private upstream change's sites


def test_derivation_matches_facts_the_harness_uses(abi):
    facts = json.loads(FACTS.read_text())['facts']
    tree, remote = facts['menu_tree']['value'], facts['remote_menu']['value']
    assert (tree['cursor_address'], tree['roots_address'], tree['root_count']) == (abi['cursor'], abi['roots_table'], abi['root_count'])
    assert remote['menu_active_address'] == abi['cursor'] + abi['active_offset']
    assert tree['descriptor']['children_offset'] == abi['child_offset']


def test_our_film_menu_constants_agree(abi):
    assert film_menu.NODE_CHILDREN == abi['child_offset']
    assert film_menu.NODE_SIZE == UPSTREAM_1037['node_bytes'] <= abi['node_size_upper_bound']


def test_saved_keys_fit_inside_the_cleared_cursor(abi):
    assert abi['saved_keys_offset'] + 4 * abi['root_count'] <= abi['active_offset']


def test_children_offset_is_x100t_not_x70(img, abi):
    counts, live = M.children_offset_census(img, abi['roots_table'], abi['root_count'], offsets=(0x18, 0x1c, 0x20, 0x24))
    assert live == 120 and counts[0x20] == 118
    assert counts[0x18] == counts[0x1c] == counts[0x24] == 0          # X70's +0x18 holds no children table here


def test_1036_save_data_root_is_empty(abi):
    assert 83 in abi['empty_roots'] and 1 not in abi['empty_roots'] and 66 not in abi['empty_roots']


def _mutated(img, address, word):
    m = M.Image([])
    m.md = img.md
    m.regions = []
    for base, data, role in img.regions:
        if base <= address < base + len(data):
            b = bytearray(data)
            b[address - base:address - base + 4] = word.to_bytes(4, 'little')
            data = bytes(b)
        m.regions.append((base, data, role))
    return m


@pytest.mark.parametrize('name,address,word,message', [
    ('memset replaced by a store loop', 0x9c316c, 0xE5801000, 'not a byte-fill memset'),      # strb -> str r1,[r0]
    ('roots span not whole words', 0x8a1134, 0xE28310FE, 'not whole words'),                  # add r1,r3,#0x2d8 -> #0xfe
    ('no getter for the last word', 0x8a1100, 0xE1A00000, 'no getter'),                       # ldr r0,[r3,r2] -> nop
    ('reset shape broken', 0x8a1124, 0xE3A01001, 'exactly one'),                              # mov r1,#0 -> mov r1,#1
])
def test_derivation_refuses_mutated_firmware(img, name, address, word, message):
    with pytest.raises(M.AbiError, match=message):
        M.derive(_mutated(img, address, word))


# ---- runtime (replay tier records): reports/custom-run/m27-abi-{closed,open,row}, read with still_effects --peek ----
RUNS = Path(__file__).resolve().parents[1] / 'reports/custom-run'


def _cursor(name):
    import struct
    r = json.loads((RUNS / name / 'run.json').read_text())
    assert r['failure'] is None
    block = bytes.fromhex(r['peek']['0xc8c0e0'])
    assert len(block) == 0x1354
    return lambda off: struct.unpack_from('<I', block, off)[0], block


def test_runtime_active_word_follows_the_menu():
    closed, _ = _cursor('m27-abi-closed')
    opened, _ = _cursor('m27-abi-open')
    assert closed(0x1350) == 0 and opened(0x1350) == 1


def test_runtime_row_word_and_history_region():
    opened, a = _cursor('m27-abi-open')
    row, b = _cursor('m27-abi-row')
    assert opened(0x8) == 0 and row(0x8) == 5
    changed = [i for i in range(0, 0x1354, 4) if a[i:i + 4] != b[i:i + 4]]
    assert any(i >= 0xfd0 + 4 * 182 for i in changed)              # history after the 182 saved keys moves
    assert all(i < 0x1350 for i in changed)                         # active stays set while navigating


def test_runtime_node_word_is_the_shooting_root(img, abi):
    opened, _ = _cursor('m27-abi-open')
    assert opened(0x0) == img.word(abi['roots_table'] + 4 * 1)      # root 1, role "shooting" in the located facts
