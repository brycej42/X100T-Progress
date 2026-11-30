# SPDX-License-Identifier: GPL-2.0-or-later
"""Film bracket capture through the stock release path, from recorded emulator runs.

Every run uses Jake's declared empty detector result at an unmeasured latency.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pytest

from x100t_dev import hook_verify
from x100t_dev.metadata_audit import maker_note

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
FILM = BASE / 'bracket-film'
FINAL = FILM / 'final'
SINGLE = BASE / 'film-processing/final2'
STILL_WORDS = 353
ETERNA_PATCH = [54.63, 23.63, 28.63]


def run(name):
    return json.loads((FINAL / name / 'run.json').read_text())


def still(name):
    rows = [row[:2] for row in json.loads((FINAL / name / 'uploads.json').read_text()) if row[0].startswith('0xfff44')]
    return [rows[index:index + STILL_WORDS] for index in range(0, len(rows), STILL_WORDS)]


def pixels(path):
    return np.asarray(Image.open(path).convert('RGB'))


def film_modes(report):
    return [frame['film_mode'][2] for frame in report['frames']]


def test_stock_bracket_without_adapter_saves_three_stock_films():
    report = run('stock')
    assert report['failure'] is None and report['adapter_mode'] == 'none'
    assert film_modes(report) == ['0000', '0002', '2001']
    assert [frame['sequence'][2] for frame in report['frames']] == ['0100', '0200', '0300']


def test_stall_needs_only_the_detector_completion():
    """Without a result, only housekeeping devices are touched after the detector starts."""
    stalled = json.loads((BASE / 'bracket/bkt17/mmio.json').read_text())
    start = max(index for index, row in enumerate(stalled) if row['a'] == '0xfff14004')
    assert stalled[start]['v'] == '0x1' and stalled[start]['pc'] == '0x146c1e4'
    assert {int(row['a'], 16) & ~0xfff for row in stalled[start + 1:]} == {0xfff85000, 0xfff55000, 0xfffa0000, 0xfff02000}
    assert json.loads((BASE / 'bracket/bkt17/run.json').read_text())['photos'] == []
    assert len(json.loads((BASE / 'bracket/bkt-face/run.json').read_text())['photos']) == 3


def test_face_results_are_declared_and_labeled():
    report = run('added')
    assert report['face_results'] == 'empty' and report['face_result_ticks'] == '2400000'


def test_added_bracket_uses_three_distinct_films():
    report = run('added')
    assert report['failure'] is None and report['brackets'] == [0, 14, 1]
    assert film_modes(report) == ['0000', '00f1', '2001']


def test_each_frame_uploads_its_film():
    added, stock = still('added'), still('stock')
    assert len(added) == len(stock) == 3
    assert added[0] == still('single-provia')[0]
    assert added[1] == still('single-eterna')[0]
    assert added[2] == stock[2]
    assert added[1] != added[0] and added[1] != added[2]


def test_uploads_come_from_the_stock_routine():
    assert {row[2] for row in json.loads((FINAL / 'added/uploads.json').read_text())} == {'0x97e034'}


def test_frames_decode_to_the_single_shot_pixels():
    assert np.array_equal(pixels(FINAL / 'added/DSCF0002.JPG'), pixels(FINAL / 'single-eterna/DSCF0001.JPG'))
    assert np.array_equal(pixels(FINAL / 'added/DSCF0001.JPG'), pixels(FINAL / 'single-provia/DSCF0001.JPG'))
    assert np.array_equal(pixels(FINAL / 'added/DSCF0003.JPG'), pixels(FINAL / 'stock/DSCF0003.JPG'))


def test_eterna_frame_keeps_the_single_shot_patch():
    assert run('added')['frames'][1]['patches'][0] == ETERNA_PATCH


def test_trace_shows_one_still_pass_per_frame():
    rows = json.loads((FINAL / 'added-trace/trace.json').read_text())
    selected = [row['selected'] for row in rows if row['hook'] == 'translate' and row['dev'] == '0x1575c7c']
    assert selected == ['0x0', '0xe', '0x1']
    assert sum(row['hook'] == 'tone_parts' for row in rows) == 3
    assert sum(row['hook'] == 'chroma_still' for row in rows) == 3


def test_saved_files_are_numbered_in_order():
    files = sorted(path.name for path in (FINAL / 'added').glob('*.JPG'))
    assert files == ['DSCF0001.JPG', 'DSCF0002.JPG', 'DSCF0003.JPG', 'DSCF0004.JPG']
    for frame in run('added')['frames']:
        assert hashlib.sha256((FINAL / 'added' / frame['file']).read_bytes()).hexdigest() == frame['sha256']
        assert Image.open(FINAL / 'added' / frame['file']).size == (4896, 3264)


def test_selected_film_and_slots_return():
    report = run('added')
    assert report['after_boot']['fsim'] == report['after_bracket']['fsim'] == 0
    assert report['brackets_after'] == report['brackets']
    assert all(sample['fsim'] == 0 for sample in report['samples'])


def test_single_after_bracket_is_a_plain_provia_frame():
    single = run('added')['single_after']
    assert len(single) == 1 and single[0]['film_mode'][2] == '0000' and single[0]['sequence'][2] == '0000'
    assert np.array_equal(pixels(FINAL / 'added/DSCF0004.JPG'), pixels(FINAL / 'single-provia/DSCF0001.JPG'))


def test_cold_restart_keeps_the_slots():
    assert json.loads((FILM / 'cold/start.json').read_text())['brackets'] == [0, 14, 1]


def test_stock_playback_opens_the_frames():
    report = json.loads((FILM / 'playback/run.json').read_text())
    assert report['failure'] is None and [row['ui'] for row in report['screens']] == [4, 4, 4, 4]
    assert report['after_playback']['ui'] == 3


def test_missing_adapter_falls_back_truthfully():
    report = run('none')
    assert report['brackets'] == [0, 0, 1] and film_modes(report) == ['0000', '0000', '2001']


def test_adapter_leaves_stock_film_frames_unchanged():
    assert np.array_equal(pixels(FINAL / 'added/DSCF0003.JPG'), pixels(FINAL / 'none/DSCF0003.JPG'))


@pytest.mark.parametrize('case', ['full2', 'low2', 'protected'])
def test_stock_refuses_without_writing_a_frame(case):
    report = json.loads((FILM / 'failure' / case / 'run.json').read_text())
    assert report['failure'] is None and report['frames'] == [] and report['after']['ui'] == 3


def test_card_with_room_takes_all_three():
    report = json.loads((FILM / 'failure/low40/run.json').read_text())
    assert [frame['film_mode'][2] for frame in report['frames']] == ['0000', '00f1', '2001']


def test_half_press_cancel_takes_nothing():
    report = json.loads((FILM / 'failure/half/run.json').read_text())
    assert report['failure'] is None and report['frames'] == []


def test_back_during_save_does_not_cut_the_sequence():
    report = json.loads((FILM / 'failure/back/run.json').read_text())
    assert [frame['film_mode'][2] for frame in report['frames']] == ['0000', '00f1', '2001']


@pytest.mark.parametrize('ticks,saved', [(200_000, 0), (800_000, 0), (1_200_000, 1), (2_400_000, 1), (6_000_000, 1)])
def test_single_with_adapter_depends_on_the_unmeasured_latency(ticks, saved):
    report = json.loads((FILM / f'sweep2/sa-{ticks}/run.json').read_text())
    assert report['failure'] is None and len(report['frames']) == saved


@pytest.mark.parametrize('ticks', [800_000, 2_400_000])
def test_single_without_adapter_passes_at_each_latency(ticks):
    assert len(json.loads((FILM / f'sweep2/sn-{ticks}/run.json').read_text())['frames']) == 1


def test_private_film_tags_match_a_native_single():
    bracket = maker_note((FINAL / 'added/DSCF0002.JPG').read_bytes())
    single = maker_note((FINAL / 'single-eterna/DSCF0001.JPG').read_bytes())
    assert {tag for tag in set(bracket) | set(single) if bracket.get(tag) != single.get(tag)} <= {'0x1100', '0x1101'}
