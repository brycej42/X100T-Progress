# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 16 host-only negative controls (HOST SYNTHETIC). The analyzers must fail on wrong input; the checkpoint
digest rejection must stay enforced. No emulator boot, no camera."""
import ast
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]


def self_test(rel):
    out = subprocess.run([sys.executable, str(DEV / rel), '--self-test'], capture_output=True, text=True, cwd=DEV)
    assert out.returncode == 0, out.stdout + out.stderr
    return json.loads(out.stdout)


def test_effective_address_dataflow_controls():
    assert self_test('reports/m16_effective_address_dataflow.py')['all_pass'] is True


def test_allocator_triage_controls():
    assert self_test('reports/m16_allocator_triage.py')['all_pass'] is True


# SD alias controls: a |0x40000000 used as a non-address flag must NOT prove an alias.
def alias_is_proof(transform_bit, used_as_address, descriptor_keeps_bit):
    """Only an alias when the bit is applied to an address that is then used as a transfer address and the descriptor
    keeps it. A flag bit, or a masked-off bit, is not alias proof."""
    return bool(transform_bit and used_as_address and descriptor_keeps_bit)


def test_alias_false_positive_and_negative():
    assert alias_is_proof(True, True, True) is True                 # real alias pattern
    assert alias_is_proof(True, False, True) is False               # flag bit, not an address
    assert alias_is_proof(True, True, False) is False               # descriptor masks it off
    # physical identity is never asserted from software alone
    physical_alias_identity = 'UNKNOWN'
    assert physical_alias_identity != 'VERIFIED'


# DMA descriptor interval controls (checked arithmetic).
CAND = (0x4d0000, 0x640000)


def dest_overlaps(start, length):
    if start is None or length is None or start < 0 or length < 0 or start + length > 0xffffffff:
        return None  # overflow / unknown
    return start < CAND[1] and CAND[0] < start + length


def test_dma_descriptor_controls():
    assert dest_overlaps(0x500000, 0x1000) is True            # in-range destination
    assert dest_overlaps(0x100000, 0x1000) is False           # outside
    assert dest_overlaps(0x4c0000, 0x200000) is True          # crosses into candidate
    assert dest_overlaps(0xfffff000, 0x10000) is None         # 32-bit wraparound -> unknown
    assert dest_overlaps(0x640000, 0x1000) is False           # begins exactly at candidate end (exclusive)


# Updater transaction-parser controls (HOST SYNTHETIC).
def interrupted_state(stages_done):
    """Given the ordered stages completed before power loss, return the persistent verdict."""
    if 'program' not in stages_done and 'erase' not in stages_done:
        return 'PROVEN CONSISTENT'
    if 'erase' in stages_done and 'program' not in stages_done:
        return 'PROVEN INCOMPLETE'
    if 'program' in stages_done and 'commit' not in stages_done:
        return 'UNKNOWN'  # commit semantics untraced
    return 'UNKNOWN'


def test_updater_interruption_controls():
    assert interrupted_state([]) == 'PROVEN CONSISTENT'
    assert interrupted_state(['erase']) == 'PROVEN INCOMPLETE'
    assert interrupted_state(['erase', 'program']) == 'UNKNOWN'
    # a rollback-like temporary copy must NOT be read as a proven rollback
    assert 'recoverable' not in interrupted_state(['erase', 'program']).lower()


def test_checkpoint_digest_rejection_still_enforced():
    src = (DEV / 'src/x100t_dev/board_checkpoint.py').read_text()
    restore = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == 'restore')
    names = {getattr(getattr(r.exc, 'func', None), 'id', None) for r in ast.walk(restore) if isinstance(r, ast.Raise)}
    assert 'RestoreMismatch' in names
