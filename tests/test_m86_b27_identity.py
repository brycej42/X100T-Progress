# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 B-27 (X100T_M86_B27_IDENTITY.md): the encodes behind each JPEG, from the recorded call sequences of
reports/custom-run/m86-b27-* (approved runner, m86_tools/scan_run.py SEQ=1: every begin at 0x1cb57a4 and start at
0x1cb52f4 with the request's words read passively).

M85 saw the still pass's stock entry run three times per JPEG with identical registers. Those three are three
different encodes sharing one encoder state (r0 0x18cd614; the request is at state + 0x28): the 160 x 120 thumbnail
(kind 0), the 320 x 240 secondary (kind 2) and the primary (kind 1, synchronized, the full output). RAW+JPEG adds the
RAF preview's own thumbnail and its 1920 x 1280 synchronized kind-1 encode. The mod's pass is armed by the primary's
start only (x100t_fx_start) and tells the RAF preview by its width."""
import json
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
RUNS = DEV / 'reports/custom-run'
BEGIN, START = '0x1cb57a4', '0x1cb52f4'
JOBS = {'single': 1, 'singles': 3, 'raw': 1, 'fsim': 3, 'identical': 3, 'brackets': 6, 'ae': 3, 'iso': 3, 'wb': 3,
        'dr': 3, 'transition': 4}
THUMB, SECONDARY, PRIMARY, PREVIEW = (0, 1, 160, 120), (2, 0, 320, 240), (1, 1, 4896, 3264), (1, 1, 1920, 1280)


def sequence(job):
    path = RUNS / f'm86-b27-{job}' / 'call-sequence.json'
    if not path.exists():
        pytest.skip(f'm86-b27-{job} not recorded')
    return json.loads(path.read_text())


def shapes(seq, point):
    return [(r[8]['kind'], r[8]['sync'], r[8]['out_w'], r[8]['out_h']) for r in seq if r[0] == point]


def jpegs(job):
    return sorted(p for p in (RUNS / f'm86-b27-{job}').glob('**/*.JPG'))


@pytest.mark.parametrize('job', sorted(JOBS))
def test_one_primary_per_jpeg(job):
    begins = shapes(sequence(job), BEGIN)
    assert begins.count(PRIMARY) == JOBS[job] == len(jpegs(job))


@pytest.mark.parametrize('job', sorted(set(JOBS) - {'raw'}))
def test_each_jpeg_is_thumbnail_secondary_primary(job):
    begins = shapes(sequence(job), BEGIN)
    assert begins == [THUMB, SECONDARY, PRIMARY] * JOBS[job]


def test_raw_jpeg_adds_the_preview_and_its_thumbnail():
    begins = shapes(sequence('raw'), BEGIN)
    assert sorted(begins) == sorted([THUMB, PREVIEW, THUMB, SECONDARY, PRIMARY])
    assert begins.index(PREVIEW) < begins.index(PRIMARY)


@pytest.mark.parametrize('job', ['single', 'fsim', 'ae'])
def test_every_begin_follows_its_own_start(job):
    seq = [r for r in sequence(job) if r[0] in (BEGIN, START)]
    for start, begin in zip(seq[0::2], seq[1::2]):
        assert (start[0], begin[0]) == (START, BEGIN)
        assert start[8]['request'] == begin[8]['request']


def test_the_three_encodes_share_the_encoder_state_but_not_the_request():
    seq = [r for r in sequence('single') if r[0] == BEGIN]
    assert {r[2] for r in seq} == {'0x18cd614'}
    assert len({r[8]['request'] for r in seq}) == 3


def primaries(job):
    return [r[8]['plane'] for r in sequence(job) if r[0] == BEGIN and (r[8]['kind'], r[8]['sync'], r[8]['out_w']) == (1, 1, 4896)]


@pytest.mark.parametrize('job', ['fsim', 'identical', 'iso'])
def test_one_acquisition_brackets_alternate_two_planes(job):
    planes = primaries(job)
    assert len(set(planes)) == 2 and planes[0] == planes[2] != planes[1]


def test_three_acquisitions_use_one_plane():
    assert len(set(primaries('ae'))) == 1


def test_a_second_press_restarts_the_plane_order():
    planes = primaries('brackets')
    assert planes[:3] == planes[3:]
