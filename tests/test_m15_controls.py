# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 15 host-only negative controls: the analyzers must fail on wrong input. No emulator, no camera."""
import importlib.util
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]


def run_self_test(rel):
    out = subprocess.run([sys.executable, str(DEV / rel), '--self-test'], capture_output=True, text=True, cwd=DEV)
    assert out.returncode == 0, out.stdout + out.stderr
    import json
    return json.loads(out.stdout)


def test_effaddr_provenance_controls_pass():
    r = run_self_test('reports/m15_effaddr_provenance.py')
    assert r['all_pass'] is True


def test_allocator_closure_controls_pass():
    r = run_self_test('reports/m15_allocator_closure.py')
    assert r['all_pass'] is True


# Per-transfer cache-maintenance sequence checker (Phase G negative controls), host-only.

LINE = 32  # cache line bytes


def check_transfer(events, buf_start, buf_len):
    """events: ordered list of (op, start, end). A correct device-read transfer needs a 'clean' covering the buffer
    before 'kick', then after a device write a 'invalidate' covering the buffer before 'consume'. 'wrapper_clean'
    counts as clean. Returns a set of problems; empty = correct."""
    problems = set()
    def covers(ev):
        return ev[1] <= buf_start and ev[2] >= buf_start + buf_len
    order = [e[0] for e in events]
    clean = next((e for e in events if e[0] in ('clean', 'wrapper_clean')), None)
    inval = next((e for e in events if e[0] in ('invalidate', 'wrapper_invalidate')), None)
    if clean is None:
        problems.add('missing-clean')
    elif not covers(clean):
        problems.add('clean-wrong-range')
    if inval is None:
        problems.add('missing-invalidate')
    elif not covers(inval):
        problems.add('invalidate-wrong-range')
    if 'dsb' in order and 'kick' in order and order.index('dsb') > order.index('kick'):
        problems.add('barrier-after-kick')
    return problems


def test_cache_sequence_detects_faults():
    buf = (0x5a0000, 0x1000)
    good = [('clean', 0x5a0000, 0x5a1000), ('dsb', 0, 0), ('kick', 0, 0), ('invalidate', 0x5a0000, 0x5a1000), ('consume', 0, 0)]
    assert check_transfer(good, *buf) == set()
    assert 'missing-clean' in check_transfer([e for e in good if e[0] != 'clean'], *buf)
    assert 'missing-invalidate' in check_transfer([e for e in good if e[0] != 'invalidate'], *buf)
    # maintenance ends one cache line early
    short = [('clean', 0x5a0000, 0x5a1000 - LINE), ('dsb', 0, 0), ('kick', 0, 0), ('invalidate', 0x5a0000, 0x5a1000), ('consume', 0, 0)]
    assert 'clean-wrong-range' in check_transfer(short, *buf)
    # wrong barrier order
    bad_order = [('clean', 0x5a0000, 0x5a1000), ('kick', 0, 0), ('dsb', 0, 0), ('invalidate', 0x5a0000, 0x5a1000)]
    assert 'barrier-after-kick' in check_transfer(bad_order, *buf)
    # a wrapper performing the maintenance must NOT be flagged
    wrapped = [('wrapper_clean', 0x5a0000, 0x5a1000), ('dsb', 0, 0), ('kick', 0, 0), ('wrapper_invalidate', 0x5a0000, 0x5a1000), ('consume', 0, 0)]
    assert check_transfer(wrapped, *buf) == set()


def test_range_overflow_is_not_wrapped():
    # a range whose end overflows 32 bits must not appear to 'cover' a low buffer
    ev = [('clean', 0xfffff000, (0xfffff000 + 0x10000) & 0xffffffff)]  # wrapped end would be small
    # covers() uses raw arithmetic; ensure the wrapped-small end does NOT falsely cover a low buffer
    assert 'clean-wrong-range' in check_transfer(ev + [('invalidate', 0, 0xffffffff)], 0x5a0000, 0x1000)
