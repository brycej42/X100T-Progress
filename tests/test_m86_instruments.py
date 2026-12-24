# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 14: a missing, malformed, stale or incomplete measurement raises; it never reads as zero or as success."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEV / 'reports'))
from m86_tools import instruments as I  # noqa: E402

GOOD = dict(entered=2, exited=2, lease_acquires=2, lease_releases=2, lease_skips=0)
FILL = lambda tid, used, size=64: bytes([tid]) * (size - used) + bytes(range(100, 100 + used))


def refused(call, text):
    with pytest.raises(I.Unmeasured, match=text):
        call()


def test_a_complete_run_is_measured():
    assert I.balance(dict(state=GOOD)) == (True, GOOD)
    assert I.balance(dict(state={**GOOD, 'exited': 1}))[0] is False
    assert I.stack_used(FILL(27, 20), 0x1000, 27, 0x1000, 64) == 20
    assert I.zero_fill_used(bytes(0x200) + b'\1' * 12, 0, 0x20c) == 12
    assert I.image(dict(code_bytes=306_428)) == (306_428, 21_252)


@pytest.mark.parametrize('state,text', [
    (None, 'no counter'), ({}, 'no counter'), ({k: v for k, v in GOOD.items() if k != 'lease_releases'}, 'lease_releases is missing'),
    ({**GOOD, 'entered': None, 'exited': None}, 'not a number'), ({**GOOD, 'entered': 'n/a'}, 'not a number'),
    ({**GOOD, 'entered': 0xffffffff}, 'not a count'), ({**GOOD, 'exited': True}, 'not a number'),
    ({**GOOD, 'entered': 0, 'exited': 0}, 'nothing to balance')])
def test_bad_counters(state, text):
    refused(lambda: I.balance(dict(state=state)), text)


def test_a_failed_run_is_not_balanced():
    refused(lambda: I.balance(dict(state=GOOD, failure='NativeError: stopped')), 'run failed')


@pytest.mark.parametrize('memory,text', [
    (bytes(64), 'all zero'), (bytes([27]) * 64, 'older'), (bytes([27]) * 30, 'outside'), (b'\5' * 64, 'guard is gone')])
def test_bad_stacks(memory, text):
    refused(lambda: I.stack_used(memory, 0x1000, 27, 0x1000, 64), text)


def test_bad_zeroed_stacks():
    refused(lambda: I.zero_fill_used(bytes(0x200), 0, 0x200), 'all zero')
    refused(lambda: I.zero_fill_used(b'\1' * 0x200, 0, 0x200), 'no measurable bound')
    refused(lambda: I.zero_fill_used(bytes(16), 0, 0x200), 'outside')


def test_bad_peeks():
    row = dict(address='0x100', bytes='0102')
    assert I.peek(dict(peeks=[row]), 0x100, 2) == b'\1\2'
    refused(lambda: I.peek(dict(peeks=[]), 0x100, 2), 'was not read')
    refused(lambda: I.peek(dict(), 0x100, 2), 'was not read')
    refused(lambda: I.peek(dict(peeks=[row]), 0x100, 4), '2 bytes read')
    refused(lambda: I.peek(dict(peeks=[row], error='x'), 0x100, 2), 'run failed')


@pytest.mark.parametrize('size,text', [(None, 'None'), (0, '0'), ('306428', '306428'), (400_000, 'exceeds')])
def test_bad_image_sizes(size, text):
    refused(lambda: I.image(dict(code_bytes=size)), text)


def test_a_stale_image_is_refused():
    refused(lambda: I.image(dict(code_bytes=306_428), 306_780), 'another build')


def test_m85_readings_hold_where_a_pass_ran():
    """The M85 rows our strict reader refuses are exactly the two whose 'balanced: true' proved nothing."""
    rows = json.loads((DEV / 'reports/m85-prov/stress/summary.json').read_text())
    assert all(row['balanced'] is True for row in rows.values())
    refusals = set()
    for name, row in rows.items():
        try:
            assert I.balance(dict(state=row, failure=row['failure']))[0]
        except I.Unmeasured:
            refusals.add(name)
    assert refusals == {'cont', 'rawconv-plain'}
