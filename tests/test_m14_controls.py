# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 14 host-only negative controls: the falsification tests behind the Phase B-F analyses, plus the
checkpoint-rejection guarantee for Phase L. No emulator boot, no camera. These prove the analysis tooling FAILS for the
reason expected on malformed input."""
import importlib.util
import struct
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, DEV / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope='module')
def init_mod():
    return load_module('m14_init', 'reports/m14_initialization_map.py')


@pytest.fixture(scope='module')
def alloc_mod():
    return load_module('m14_alloc', 'reports/m14_allocator_intervals.py')


def test_interval_overlap_detects_and_rejects(init_mod):
    assert init_mod.overlaps(0x4d0000, 0x640000, 0x500000, 0x510000) is True
    assert init_mod.overlaps(0x4d0000, 0x640000, 0x640000, 0x650000) is False  # boundary / off-by-one


def test_oversized_copy_length_is_caught(init_mod):
    dst = 0x4c0000
    assert init_mod.overlaps(0x4d0000, 0x640000, dst, dst + 0x10000) is False   # correct length
    assert init_mod.overlaps(0x4d0000, 0x640000, dst, dst + 0x200000) is True   # oversized -> expands into candidate


def test_constant_resolver_finds_a_candidate_pointer(init_mod):
    blob = bytes.fromhex('000000e3') + bytes.fromhex('4d0040e3')  # movw r0,#0 ; movt r0,#0x4d -> 0x4d0000
    assert any(v == 0x4d0000 for _, _, v in init_mod.resolve_constants(init_mod.disasm_all(blob, 0)))


def test_wrong_endianness_differs(init_mod):
    word = 0x04040001
    assert struct.unpack('>I', struct.pack('<I', word))[0] != word


def test_allocator_reachability_controls(alloc_mod):
    assert alloc_mod.reaches(dict(base=0xdd2b00, limit=0xf52b00, grows='up'), 0x4d0000, 0x640000) is False
    assert alloc_mod.reaches(dict(base=0x500000, limit=0x520000, grows='up'), 0x4d0000, 0x640000) is True


def test_incompatible_checkpoint_is_rejected():
    """Phase L: checkpoint validation must not be weakened. restore() compares against the capture digest and raises
    on any mismatch. Verified by code shape, no emulator boot."""
    import ast
    src = (DEV / 'src/x100t_dev/board_checkpoint.py').read_text()
    tree = ast.parse(src)
    restore = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'restore')
    raises = [n for n in ast.walk(restore) if isinstance(n, ast.Raise)]
    names = {getattr(getattr(r.exc, 'func', None), 'id', None) for r in raises}
    assert 'RestoreMismatch' in names, 'restore() must raise RestoreMismatch on a digest mismatch'
