# SPDX-License-Identifier: GPL-2.0-or-later
"""M44 host tier: the reference chart, native halation, Color Chrome, FX Blue and grain in the emulated camera's JPEG,
per-size support, RAW+JPEG and persistence (X100T_M44_NATIVE_EFFECTS.md, X100T_M44_IMAGE_QUALITY.md). Recorded-output
and static checks; no emulator run, no camera."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import test_chart as T  # noqa: E402

PROV = DEV / 'reports/m44-prov'
EFFECTS = json.loads((PROV / 'effects.json').read_text())
ROWS = {r['run'][4:]: r for r in EFFECTS['rows'] if not r.get('missing')}
SIZES = ('L-3x2', 'L-16x9', 'L-1x1', 'M-3x2', 'M-16x9', 'M-1x1', 'S-3x2', 'S-16x9', 'S-1x1')
JPEG = {'L-3x2': (4896, 3264), 'L-16x9': (4896, 2760), 'L-1x1': (3264, 3264), 'M-3x2': (3456, 2304), 'M-16x9': (3456, 1944),
        'M-1x1': (2304, 2304), 'S-3x2': (2496, 1664), 'S-16x9': (2496, 1408), 'S-1x1': (1664, 1664)}


def disc_ring(run, ground, radius, ring=1, field='luma_change'):
    disc = next(d for d in ROWS[run]['regions']['discs'] if d['ground'] == ground and d['radius'] == radius)
    return disc['rings'][ring][field]


def patch(run, name, field):
    return next(p for p in ROWS[run]['regions']['patches'] if p['patch'] == name)[field]


# ---------------- chart ----------------
def test_chart_is_deterministic_and_keeps_padding():
    assert T.digest() == EFFECTS['chart_sha256'] == EFFECTS['chart_fidelity']['chart_sha256']
    plane = bytes(range(256)) * (T.HEIGHT * 9888 // 256)
    rows = np.frombuffer(T.pack(plane, 9888), np.uint8).reshape(T.HEIGHT, 9888)
    assert (rows[:, T.WIDTH * 2:] == np.frombuffer(plane, np.uint8).reshape(T.HEIGHT, 9888)[:, T.WIDTH * 2:]).all()
    y, _, _ = T.chart()
    assert (y == 0).mean() < 0.1 and (y == 255).mean() < 0.1 and len(np.unique(y)) > 200


def test_camera_jpeg_reproduces_the_chart():
    fidelity = EFFECTS['chart_fidelity']
    assert fidelity['luma_mean_abs'] < 2.5 and fidelity['chroma_mean_abs'] < 0.5


def test_off_repeats_exactly():
    assert ROWS['chart-off-repeat']['identical']


# ---------------- grain ----------------
def test_grain_by_tone():
    steps = {s['level']: s for s in ROWS['grain-strong']['regions']['gray_steps']}
    assert steps[51]['noise_sd'] > steps[153]['noise_sd'] > steps[204]['noise_sd'] > 2
    assert steps[0]['noise_sd'] == steps[255]['noise_sd'] == 0
    assert ROWS['grain-strong']['chroma_mean_abs'] == 0 and ROWS['grain-weak']['luma_diff_sd'] < ROWS['grain-strong']['luma_diff_sd']


# ---------------- halation ----------------
def test_halation_grows_with_strength_and_depends_on_the_surround():
    rings = [disc_ring(f'halo-{s}-warm', 'dark', 60) for s in ('weak', 'medium', 'strong')]
    assert rings[0] < rings[1] < rings[2]
    assert disc_ring('halo-strong-warm', 'dark', 60) > 3 * disc_ring('halo-strong-warm', 'mid', 60)
    assert abs(disc_ring('halo-strong-warm', 'dark', 60, ring=0)) < 3          # the disc itself is untouched


def test_halation_colors():
    assert disc_ring('halo-strong-neutral', 'dark', 60, field='cr_change') == 0 == disc_ring('halo-strong-neutral', 'dark', 60, field='cb_change')
    assert disc_ring('halo-strong-red', 'dark', 60, field='cr_change') > disc_ring('halo-strong-warm', 'dark', 60, field='cr_change') > 10
    assert disc_ring('halo-strong-red', 'dark', 60, field='cb_change') < -20


# ---------------- Color Chrome and FX Blue ----------------
def test_color_chrome_deepens_saturated_colors_and_leaves_neutrals():
    for name in ('red', 'blue', 'magenta'):
        assert patch('chrome-strong', name, 'luma_change') < patch('chrome-weak', name, 'luma_change') < 0
        assert abs(patch('chrome-strong', name, 'hue_change_degrees')) < 3
    for name in ('neutral 20', 'neutral 50', 'neutral 80'):
        assert patch('chrome-strong', name, 'luma_change') == 0 == patch('chrome-strong', name, 'chroma_change')


def test_fx_blue_acts_on_blues_only():
    for name in ('blue', 'cyan', 'sky'):
        assert patch('chrome-blue-strong', name, 'luma_change') < -20
    for name in ('red', 'yellow', 'orange', 'skin light', 'skin dark', 'neutral 50'):
        assert patch('chrome-blue-strong', name, 'luma_change') == 0


# ---------------- combination, recall, persistence ----------------
def test_all_effects_apply_together():
    state = ROWS['all']['state']
    assert (state['strength'], state['halo'], state['effect'], state['blue'], state['grain_ok']) == (3, 3, 2, 2, 1)
    assert ROWS['all']['pass_emulated_seconds'][0] < 2


def test_recalled_slots_apply_their_effects():
    assert (ROWS['recall-c2']['state']['halo'], ROWS['recall-c2']['state']['fsim']) == (3, 20)
    assert (ROWS['recall-c3']['state']['effect'], ROWS['recall-c3']['state']['blue']) == (2, 2)


def test_restart_reproduces_the_live_settings():
    assert ROWS['restart-shot']['pixel_sha256'] == ROWS['all']['pixel_sha256']


def test_pitch_is_logged_per_shot():
    assert {r['state']['pitch'] for r in ROWS.values()} == {9888}
    source = (DEV / 'mod/x100t_still_effects.c').read_text()
    assert 'x100t_fx[FX_PITCH] = pitch;' in source


# ---------------- sizes ----------------
@pytest.mark.parametrize('label', SIZES)
def test_effects_apply_at_every_size(label):
    row = ROWS[f'size-{label}-all']
    assert row['size'] == list(JPEG[label]) == row['reference_size']
    assert not row['identical'] and row['luma_diff_sd'] > 3
    assert row['state']['begin'] == [[4896, 3264, '0x46a0e7c0', JPEG[label][0]]] and row['state']['pitch'] == 9888


# ---------------- RAW+JPEG ----------------
def test_effects_never_touch_raw_samples():
    rows = [r for r in json.loads((PROV / 'raw.json').read_text()) if r.get('same')]
    assert rows
    for r in rows:
        assert r['same']['cfa_data'] and not r['same']['jpeg']


# ---------------- seeds ----------------
def test_shots_in_one_session_get_different_grain():
    seeds = json.loads((PROV / 'seeds.json').read_text())
    for mode in ('0', '1'):
        assert len(set(seeds[mode]['seeds'])) == 2 and not seeds[mode]['identical_pixels']
