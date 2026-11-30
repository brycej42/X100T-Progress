# SPDX-License-Identifier: GPL-2.0-or-later
"""M34 host tier: flash ledger v3 (F16/F19 through the static section table) with mutation controls, the movie-refusal
condition evaluator, and the Wi-Fi feasibility facts of the pinned emulator. No camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
from m34_tools import flash_ledger_m34 as L  # noqa: E402
from m34_tools import movie_warp as M  # noqa: E402

PROV = DEV / 'reports/m34-prov'


@pytest.fixture(scope='module')
def units():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


@pytest.fixture(scope='module')
def entries(units):
    return W.entry_set(units)


@pytest.fixture(scope='module')
def table():
    return L.table_bytes_from_firmware()


def patched(table, index, word, value):
    b = bytearray(table)
    b[0x24 * index + 4 * word:0x24 * index + 4 * word + 4] = value.to_bytes(4, 'little')
    return bytes(b)


def test_ledger_v3_counts():
    d = json.loads((PROV / 'flash_ledger_m34.json').read_text())
    assert d['sites'] == 24 == sum(d['counts'].values())
    assert d['counts']['UNKNOWN'] == 10 and d['counts']['BOUNDED_STATIC_TABLE'] == 2 and 'OVERLAP_RETAINED' not in d['counts']
    assert d['changed'] == [{'id': 'F16', 'site': '0x94e23c', 'm32': 'UNKNOWN', 'm34': 'BOUNDED_STATIC_TABLE', 'span': ['0x130000', '0x4d0000']},
                            {'id': 'F19', 'site': '0x94e350', 'm32': 'UNKNOWN', 'm34': 'BOUNDED_STATIC_TABLE', 'span': ['0x640000', '0x6e0000']}]


def test_static_table_entries_from_firmware(table):
    assert L.entry(table, 2) == dict(index=2, dest=0x130000, flash=0x10A0000, length=0x3A0000)
    assert L.entry(table, 3) == dict(index=3, dest=0x640000, flash=0x1660000, length=0xA0000)


def test_ram_copy_equals_the_firmware_unit(table):
    d = json.loads((PROV / 'directory/directory.json').read_text())
    ram = b''.join(int(w, 16).to_bytes(4, 'little') for e in d['entries'] for w in e['words'])
    assert d['pointer'] == '0x408a0040' and table[:len(ram)] == ram


def test_f16_ends_exactly_at_the_candidate(units, entries, table):
    got, why = L.resolve(units, entries, table, 0x94e23c)
    assert why is None and got['span'] == ['0x130000', '0x4d0000'] and got['region'] == 'OUTSIDE' and got['blocks'] == 29


def test_one_more_byte_in_entry_2_overlaps(units, entries, table):
    got, _ = L.resolve(units, entries, patched(table, 2, 6, 0x3A0001), 0x94e23c)
    assert got['region'] == 'OVERLAP_RETAINED' and got['span'] == ['0x130000', '0x4f0000']


def test_entry_3_moved_down_overlaps(units, entries, table):
    got, _ = L.resolve(units, entries, patched(table, 3, 1, 0x5E0000), 0x94e350)
    assert got['region'] == 'OVERLAP_RETAINED'


def test_alias_destination_is_reduced(units, entries, table):
    got, _ = L.resolve(units, entries, patched(table, 2, 1, 0x40130000), 0x94e23c)
    assert got['span'] == ['0x130000', '0x4d0000']


def test_missing_entry_stays_unknown(units, entries, table):
    got, why = L.resolve(units, entries, patched(table, 2, 0, 0x99), 0x94e23c)
    assert got is None and 'no entry' in why


def test_changed_loader_shape_stays_unknown(entries, table, units):
    from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    md.detail = True

    class Patched:
        def ins(self, a):
            if a == 0x94e224:                                   # ldr r2, [r3, #4] -> ldr r2, [r3, #8]
                return next(md.disasm((0xE5932008).to_bytes(4, 'little'), a))
            return units.ins(a)

        def __getattr__(self, name):
            return getattr(units, name)
    got, why = L.resolve(Patched(), entries, table, 0x94e23c)
    assert got is None and 'shape' in why


def test_movie_refusal_is_the_nonzero_0x30_and_0x48():
    d = json.loads((PROV / 'movie-warp/warp.json').read_text())
    assert d['failure'] == 'NativeError: warp geometry exceeds packed422 endpoint law'
    assert d['failed_law'] == ['0x24, 0x30, 0x48 are zero']
    assert (d['registers']['0x30'], d['registers']['0x48'], d['registers']['0x24']) == ('0x40004', '0x3e003e0', '0x0')
    assert not any(p['failed'] for p in d['preconditions'])


def test_warp_evaluator_against_a_model_passing_file():
    ok = {0x148: 0x21, 0x4: 0, 0x14: 2176, 0x20: 2560, 0x18: (3264 << 16) | 4352, 0x28: (1920 << 16) | 2560,
          0x54: (1919 << 16) | 2559, 0x34: 0, 0x40: 4096, 0x44: 4096, 0x4C: 0x10001}
    pre, law, _ = M.conditions(ok)
    assert not any(f for _, f in pre + law)
    pre, law, _ = M.conditions({**ok, 0x30: 0x40004})
    assert [n for n, f in law if f] == ['0x24, 0x30, 0x48 are zero']


def test_pinned_emulator_has_no_wifi_capability_reply():
    fork = DEV / 'fork/fujimod/crates'
    mt = (fork / 'emulator-parts-io/src/wifi_module/mt5931.rs').read_text()
    assert 'NIC capability reply unqualified' in mt
    assert 'zero-filling extra capability words is not supported' in ' '.join((fork / 'emulator-parts-io/src/wifi_module/README.md').read_text().split())
    assert not any('capability_reply' in p.read_text(errors='ignore') for p in (fork / 'catalog-run-inputs/src').rglob('*.rs'))
