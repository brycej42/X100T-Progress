# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 host tier: F14's dispatch (the storage command table and the file-read request that reaches it) and the M40
flash ledger. No camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402

PROV = DEV / 'reports/m40-prov'


@pytest.fixture(scope='module')
def firmware():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


@pytest.fixture(scope='module')
def data():
    from m25_tools.exec_units import load_units
    return load_units(executable_only=False)


def ins(fw, a):
    i = fw.ins(a)
    return '%s %s' % (i.mnemonic, i.op_str)


def word(units, address):
    u = next(u for u in units if u.address <= address < u.address + len(u.data))
    return int.from_bytes(bytes(u.data)[address - u.address:address - u.address + 4], 'little')


def test_storage_command_table_maps_0x2c18_to_the_f14_handler(data):
    table = [(word(data, 0xb46aa0 + 8 * k), word(data, 0xb46aa4 + 8 * k)) for k in range(4)]
    assert table == [(0x2c17, 0x98f0c4), (0x2c18, 0x99c8dc), (0x2c19, 0x98f204), (0x2c1a, 0x98f288)]
    assert word(data, 0x99e31c) == 0xb46aa0                                      # referenced beside the sender


def test_0x2c18_is_built_from_the_read_wrapper_arguments(firmware):
    assert [ins(firmware, a) for a in (0x999aa0, 0x999aa4, 0x999aa8, 0x999aac)] == [
        'str r4, [fp, #-0x7c]', 'str r5, [fp, #-0x78]', 'str r6, [fp, #-0x74]', 'str r7, [fp, #-0x70]']
    assert ins(firmware, 0x999ab4) == 'movw r3, #0x2c18' and ins(firmware, 0x999aec) == 'bl #0x99e1cc'
    assert ins(firmware, 0x99a254) == 'bl #0x9999b4'                            # inside storage_read_async_wrapper
    assert 0x99a23c <= 0x99a254 < 0x99a29c                                       # the wrapper before storage_write_file_async


def test_f14_reads_its_destination_and_length_from_the_request(firmware):
    assert [ins(firmware, a) for a in (0x99c914, 0x99c918)] == ['ldr r5, [r4, #0xc]', 'ldr r4, [r4, #8]']


def test_m40_flash_ledger():
    d = json.loads((PROV / 'flash_ledger_m40.json').read_text())
    by = {s['id']: s for s in d['sites']}
    assert by['F14']['category'] == 'UNKNOWN' and by['F11']['category'] == 'CONDITIONAL_BOUND'
    assert d['counts'] == {'CONDITIONAL_BOUND': 8, 'OBSERVED_OUTSIDE': 1, 'UNKNOWN': 1} and d['proven_bounded'] == 0


def test_m40_parity_inventory_is_generated_fresh(tmp_path, monkeypatch):
    from m40_tools import parity_m40 as P
    monkeypatch.setattr(P, 'OUT', tmp_path)
    P.main()
    for name in ('fujimod_020_inventory_m40.generated.json', 'fujimod_020_inventory_m40.generated.md'):
        assert (tmp_path / name).read_text() == (PROV / 'parity' / name).read_text()
    d = json.loads((tmp_path / 'fujimod_020_inventory_m40.generated.json').read_text())
    by = {row['name']: row for row in d['features']}
    assert by['GRAIN EFFECT']['host_implemented'] and not by['GRAIN EFFECT']['emulator_implemented']
    assert not any(row['camera_ready'] for row in d['features'])
    assert d['counts'] == {'BLOCKED': 13, 'EMULATOR IMPLEMENTED': 2, 'HOST + EMULATOR IMPLEMENTED': 3, 'HOST IMPLEMENTED': 5,
                           'NOT IMPLEMENTED': 33}


# ---------------- X100T values for upstream's film library (a private upstream change's blocker) ----------------
def test_x100t_film_library_facts():
    d = json.loads((PROV / 'x100t_film_lib_facts.json').read_text())
    by = {f['symbol']: f for f in d['facts']}
    assert {k: by[k]['address'] for k in by} == {
        'ui_film_conversion_slot': '0xb58bcc', 'ui_film_bracket_0_conversion_slot': '0xb58bd4',
        'ui_film_bracket_1_conversion_slot': '0xb58bd8', 'ui_film_bracket_2_conversion_slot': '0xb58bdc',
        'ui_film_compatibility_keys': '0xa750d4', 'ui_film_compatibility_rules': '0xa752a8', 'ui_input_set_fsim': '0x9031fc'}
    slots = [by[k] for k in by if k.endswith('conversion_slot')]
    assert all(f['checks']['conversion_rows_0_to_13'] for f in slots)
    assert [by['ui_film_bracket_%d_conversion_slot' % k]['checks']['points_to'] for k in range(3)] == ['0xa843a8', '0xa7e08c', '0xa83678']
    assert by['ui_film_compatibility_keys']['checks']['keys_shape']
    assert by['ui_film_compatibility_keys']['checks']['reader_instruction'] == 'movw r2, #0x50d4'
    assert by['ui_input_set_fsim']['checks']['mnemonic_similarity'] == 1.0


def test_x100t_film_facts_regenerate_identically(tmp_path, monkeypatch):
    from m40_tools import x100t_film_facts as F
    monkeypatch.setattr(F, 'OUT', tmp_path / 'facts.json')
    F.main()
    assert (tmp_path / 'facts.json').read_text() == (PROV / 'x100t_film_lib_facts.json').read_text()
