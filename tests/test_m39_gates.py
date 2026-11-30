# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 host tier: static evidence behind the power-off refusal (stock's I2C device table, the device-0x0a path, the two
emulators' bus1 models), the F11/F14 ledger, the forward section-table flow method with controls, the movie warp table
selection, and the FujiMod 0.2.0 parity inventory. No camera."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
WORKSPACE = DEV.parents[1]
for p in ('reports', 'reports/m17_tools', 'src'):
    if str(DEV / p) not in sys.path:
        sys.path.insert(0, str(DEV / p))
from m27_tools import witness_independent as W  # noqa: E402
from m39_tools import section_table_flow as F  # noqa: E402

PROV = DEV / 'reports/m39-prov'
FORK_I2C = DEV / 'fork/fujimod/crates/emulator-exr2-i2c/src/secondary.rs'
WORKSPACE_I2C = WORKSPACE / 'fujimod/crates/emulator-exr2-i2c/src/secondary.rs'


@pytest.fixture(scope='module')
def firmware():
    from m25_tools.exec_units import load_units
    return W.Units([(u.name, u.address, u.data) for u in load_units()])


@pytest.fixture(scope='module')
def data():
    from m25_tools.exec_units import load_units
    return [u for u in load_units(executable_only=False)]


def ins(fw, a):
    i = fw.ins(a)
    return '%s %s' % (i.mnemonic, i.op_str)


def word_at(units, address, size=4):
    u = next(u for u in units if u.address <= address < u.address + len(u.data))
    return bytes(u.data)[address - u.address:address - u.address + size]


# ---------------- Gate 1: the device-0x0a path ----------------
def test_stock_i2c_device_table_entry_8_is_address_0x0a_on_bus1(data):
    entry = word_at(data, 0xaee3a0 + 12 * 8, 12)
    assert entry[0] == 0x0a and int.from_bytes(entry[8:12], 'little') == 1             # address, channel 1 (bus1)
    assert int.from_bytes(word_at(data, 0xaee3a0 + 8, 4), 'little') == 1 and word_at(data, 0xaee3a0, 1)[0] == 0x30


def test_power_off_path_always_reaches_device_0x0a(firmware):
    assert ins(firmware, 0x11df60c) == 'bl #0x960790' and ins(firmware, 0x960798) == 'bl #0x961028'
    assert [ins(firmware, a) for a in (0x961040, 0x96104c, 0x96105c)] == ['bl #0x9608d4', 'bl #0x960ae0', 'bl #0x96090c']
    for guard in (0x9608fc, 0x960b08):                                                  # both guards return 0
        assert ins(firmware, guard) == 'mov r0, #0'
    assert [ins(firmware, a) for a in (0x960920, 0x960930, 0x96093c)] == ['mov r3, #0xc', 'mov r0, #8', 'bl #0x94aa0c']
    assert ins(firmware, 0x94abc0) == 'str r1, [r3, r2, lsl #6]'                         # the refused transmit


def test_the_two_emulators_differ_in_the_bus1_model():
    fork, workspace = FORK_I2C.read_text(), WORKSPACE_I2C.read_text()
    assert 'Local X100T fork: USB charge controller at address 10' in fork and 'CHARGE_BANK' in fork
    assert 'CHARGE_BANK' not in workspace
    native = lambda root: hashlib.sha256((root / 'bindings/python/python/fujimod/_native.pyd').read_bytes()).hexdigest()
    assert native(DEV / 'fork/fujimod').startswith('bd5b709e') and native(WORKSPACE / 'fujimod').startswith('e9d6c57f')


def test_fork_env_selects_the_fork_emulator():
    text = (DEV / 'fork_env.sh').read_text()
    assert 'usbcharge bank at bus 1 address 10' in text and 'fork/fujimod/bindings/python/python' in text


# ---------------- Gate 4: F11 and F14 ----------------
def test_f11_constant_callers_and_unreferenced_wrapper(firmware, data):
    for call in (0x1a0255c, 0x1a0c3ec):
        window = [ins(firmware, a) for a in range(call - 0x1c, call + 4, 4)]
        assert 'mov r2, #0x20000' in window and any('movt' in w and '#0x426f' in w for w in window) and window[-1] == 'bl #0x94de5c'
    target = 0x94dfa4
    for u in data:
        raw = bytes(u.data)
        assert target.to_bytes(4, 'little') not in raw
    d = json.loads((PROV / 'flash_ledger_m39.json').read_text())
    by = {s['id']: s for s in d['sites']}
    assert by['F11']['category'] == 'CONDITIONAL_BOUND' and by['F14']['category'] == 'UNKNOWN'
    assert d['counts'] == {'CONDITIONAL_BOUND': 8, 'OBSERVED_OUTSIDE': 1, 'UNKNOWN': 1} and d['proven_bounded'] == 0


def test_f14_is_reached_through_a_function_table(firmware, data):
    assert int.from_bytes(word_at(data, 0xb46aac), 'little') == 0x99c8dc
    assert [ins(firmware, a) for a in (0x99c914, 0x99c940, 0x99c944)] == ['ldr r5, [r4, #0xc]', 'tst r5, #1', 'addne r2, r5, #1']


# ---------------- Gate 5: forward section-table flow, with controls ----------------
B = 0x300000
RET = 0xE12FFF1E


def flow(words, extra=()):
    blob = b''.join(w.to_bytes(4, 'little') for w in words) + b'\0' * 64
    units = W.Units([('t', B, blob), *extra])
    rows = []
    stores, escapes, end = F.follow(units, B + 4, {0: 'P'}, F.CALLER_LIMIT)
    return stores, escapes, end


def test_control_store_through_the_pointer_is_found():
    stores, _, _ = flow([0xEB000000, 0xE5801004, RET])                 # bl getter; str r1, [r0, #4]
    assert [s['ins'] for s in stores] == ['str r1, [r0, #4]']


def test_control_load_through_the_pointer_then_store_is_found():
    stores, _, _ = flow([0xEB000000, 0xE5902000, 0xE5821000, RET])     # ldr r2, [r0]; str r1, [r2]
    assert stores and stores[0]['mark'] == 'T'


def test_control_escape_is_reported():
    _, escapes, _ = flow([0xEB000000, 0xE1A01000, 0xEB000010, RET])    # mov r1, r0; bl X
    assert escapes and escapes[0]['args'] == {0: 'P', 1: 'P'}


def test_control_overwritten_pointer_is_not_reported():
    stores, escapes, _ = flow([0xEB000000, 0xE3A00005, 0xE5801000, RET])  # mov r0, #5; str r1, [r0]
    assert not stores and not escapes


def test_section_table_flow_results():
    d = json.loads((PROV / 'section_table_flow.json').read_text())
    assert d['accessor_calls'] == 16 and d['caller_stores'] == 0 and d['callee_stores'] == 0
    assert d['escapes'] == 1 and d['callees'][0]['callee'] == '0x9209dc'


# ---------------- Gate 6: the movie warp table ----------------
def test_warp_table_pointer_is_chosen_in_one_builder(firmware):
    assert ins(firmware, 0x117dad8) == 'bl #0x97ee64'
    assert [ins(firmware, a) for a in (0x117d994, 0x117d998, 0x117d99c)] == ['movw r3, #0x605c', 'movt r3, #0x157', 'str r3, [r5, #0x48]']
    assert [ins(firmware, a) for a in (0x117d97c, 0x117d980)] == ['mov r3, #0', 'str r3, [r5, #0x48]']
    assert [ins(firmware, a) for a in (0x117d9d4, 0x117d9d8)] == ['bl #0x117101c', 'str r4, [r5, #0x48]']


# ---------------- Addendum Gate A: the parity inventory ----------------
def test_parity_inventory_is_complete_and_generated_fresh(tmp_path, monkeypatch):
    from m39_tools import parity_inventory as P
    monkeypatch.setattr(P, 'OUT', tmp_path)
    P.main()
    for name in ('fujimod_020_inventory.generated.json', 'fujimod_020_inventory.generated.md'):
        assert (tmp_path / name).read_text() == (PROV / 'parity' / name).read_text()
    d = json.loads((tmp_path / 'fujimod_020_inventory.generated.json').read_text())
    required = set(P.FIELDS) | {'upstream_documented', 'public_implementation', 'licensing', 'not_implemented', 'camera_ready'}
    assert len(d['features']) >= 50
    for row in d['features']:
        assert required <= set(row) and row['upstream_documented'] and not row['camera_ready']
        assert row['source_url'].startswith('https://fujimod.com/')
        assert 'not open source' in row['public_implementation']
    blocked = {row['category'] for row in d['features'] if row['blocked']}
    assert all(row['blocked'] for row in d['features'] if row['category'] == 'Movie recording')
    assert {'Movie recording', 'Focus and exposure'} <= blocked
    lib = [row for row in d['features'] if row['name'].startswith('Recipes: library')][0]
    assert lib['host_implemented'] and lib['emulator_implemented'] and 'M39' in lib['x100t_current']
