# SPDX-License-Identifier: GPL-2.0-or-later
"""Grain engine on synthetic planes, plus recorded runs through the stock JPEG encoder."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pytest

from x100t_dev import grain_engine as grain, hook_verify

R = hook_verify.ROOT / '.tools/x100t-dev/reports/grain'
W, H, PITCH = 512, 256, 1056
SETTINGS = [(s, z) for s in (grain.WEAK, grain.STRONG) for z in (grain.SMALL, grain.LARGE)]


def plane(y=118, pad=0xa5):
    lines = np.full((H, PITCH), pad, np.uint8)
    lines[:, :W * 2] = np.tile(np.array([y, y, 121, 134], np.uint8), W // 2)
    return lines.ravel()


def luma(out):
    return grain.luma(out, W, H, PITCH).astype(np.float64)


def test_off_is_identity():
    source = plane()
    assert np.array_equal(grain.apply_plane(source, W, H, PITCH, grain.Setting()), source)


def test_output_is_deterministic():
    setting = grain.Setting(grain.STRONG, grain.LARGE, 7)
    assert np.array_equal(grain.apply_plane(plane(), W, H, PITCH, setting), grain.apply_plane(plane(), W, H, PITCH, setting))


def test_seed_changes_the_field():
    a = grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.WEAK, grain.SMALL, 1))
    b = grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.WEAK, grain.SMALL, 2))
    assert not np.array_equal(a, b)


@pytest.mark.parametrize('strength,size', SETTINGS)
def test_chroma_and_padding_are_untouched(strength, size):
    source = plane()
    out = grain.apply_plane(source, W, H, PITCH, grain.Setting(strength, size)).reshape(H, PITCH)
    original = source.reshape(H, PITCH)
    assert np.array_equal(out[:, W * 2:], original[:, W * 2:])
    assert np.array_equal(out[:, 2:W * 2:4], original[:, 2:W * 2:4])
    assert np.array_equal(out[:, 3:W * 2:4], original[:, 3:W * 2:4])


@pytest.mark.parametrize('size', [grain.SMALL, grain.LARGE])
def test_strong_is_about_twice_weak(size):
    weak = luma(grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.WEAK, size))).std()
    strong = luma(grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.STRONG, size))).std()
    assert 1.8 < strong / weak < 2.2


def test_large_is_more_correlated_than_small():
    small = luma(grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.STRONG, grain.SMALL)))
    large = luma(grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.STRONG, grain.LARGE)))
    assert grain.autocorrelation(large, 2) > grain.autocorrelation(small, 2) + 0.3


def test_large_has_no_two_pixel_blocks():
    """A 2x2 replicated field would repeat exactly on even pairs and not on odd pairs."""
    y = luma(grain.apply_plane(plane(), W, H, PITCH, grain.Setting(grain.STRONG, grain.LARGE)))
    even = np.abs(y[:, 0:-1:2] - y[:, 1::2]).mean()
    odd = np.abs(y[:, 1:-1:2] - y[:, 2::2]).mean()
    assert abs(even - odd) < 0.05 * max(even, odd)


def test_bands_do_not_show_in_the_field():
    whole = grain.field(0, 256, 128, grain.LARGE, 3)
    pieces = np.vstack([grain.field(first, 64, 128, grain.LARGE, 3) for first in range(0, 256, 64)])
    assert np.array_equal(whole, pieces)


@pytest.mark.parametrize('level', [0, 255])
def test_extremes_saturate_without_wrapping(level):
    y = luma(grain.apply_plane(plane(level), W, H, PITCH, grain.Setting(grain.STRONG, grain.LARGE)))
    assert y.min() >= 0 and y.max() <= 255
    assert abs(y.mean() - level) < 4


def test_weights_are_integer_and_hypothetical_shape():
    assert grain.WEIGHTS.dtype == np.int32 and grain.WEIGHTS[128] > grain.WEIGHTS[10] > 0


def report(name):
    return json.loads((R / name / 'run.json').read_text())


def test_off_through_the_stock_encoder_matches_no_grain():
    assert report('off')['photos'][0]['sha256'] == report('none')['photos'][0]['sha256']
    assert report('off')['bytes_changed'] == 0


def test_stopping_before_encode_leaves_the_stock_baseline():
    assert report('none')['photos'][0]['sha256'].startswith('b1d60645abb5de18')


@pytest.mark.parametrize('name', ['ws', 'wl', 'ss', 'sl'])
def test_grain_survives_stock_encoding_with_tags_intact(name):
    measured = json.loads((R / 'measurements.json').read_text())[name]
    assert measured['residual_std'] > 0.5 and measured['tags_changed'] == []
    assert list(measured['size']) == [4896, 3264]


def test_size_survives_jpeg():
    measured = json.loads((R / 'measurements.json').read_text())
    assert measured['wl']['lag'][1] > measured['ws']['lag'][1] + 0.3
    assert measured['sl']['lag'][1] > measured['ss']['lag'][1] + 0.3


def test_strength_survives_jpeg():
    measured = json.loads((R / 'measurements.json').read_text())
    assert 1.6 < measured['ss']['residual_std'] / measured['ws']['residual_std'] < 2.2


def test_developed_plane_format_is_recorded():
    run = json.loads((R / 'plane1/run.json').read_text())
    addresses = {(row[0], row[1]) for row in run['rows']}
    assert ('0xfff40048', '0x1350') in addresses and ('0xfff40058', '0x46a0e7c0') in addresses
    assert ('0xfff40038', '0x13200cc0') in addresses
