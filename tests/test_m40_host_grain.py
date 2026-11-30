# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 host tier: the first original host image effect, grain (src/x100t_dev/host_grain.py). Written before the
implementation. Not FujiMod's algorithm, no pixel-equivalence claim, and not an in-camera or emulator effect."""
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import host_grain as G  # noqa: E402

SHOT = DEV / 'reports/custom-run/m38-exchange-c3/DSCF0001.JPG'


def gray(tmp_path, name='flat.png', mode='RGB', value=128, size=(64, 48)):
    path = tmp_path / name
    Image.new(mode, size, value if mode == 'L' else (value, value, value)).save(path)
    return path


def test_writes_a_separate_file_and_leaves_the_original_unchanged(tmp_path):
    source = tmp_path / 'shot.jpg'
    source.write_bytes(SHOT.read_bytes())
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    out = tmp_path / 'shot-grain.jpg'
    record = G.apply(source, out, strength='weak', size='small', seed=1)
    assert hashlib.sha256(source.read_bytes()).hexdigest() == before and out.exists()
    assert record['input_sha256'] == before and record['output'] == str(out)


def test_same_settings_and_seed_give_identical_bytes(tmp_path):
    source = gray(tmp_path)
    a, b, c = tmp_path / 'a.png', tmp_path / 'b.png', tmp_path / 'c.png'
    G.apply(source, a, 'strong', 'large', seed=7)
    G.apply(source, b, 'strong', 'large', seed=7)
    G.apply(source, c, 'strong', 'large', seed=8)
    assert a.read_bytes() == b.read_bytes() != c.read_bytes()


def test_dimensions_and_mode_are_kept(tmp_path):
    for mode in ('RGB', 'L'):
        source = gray(tmp_path, 'in-%s.png' % mode, mode=mode, size=(33, 17))
        out = tmp_path / ('out-%s.png' % mode)
        G.apply(source, out, 'weak', 'small', seed=3)
        image = Image.open(out)
        assert image.size == (33, 17) and image.mode == mode


def test_grain_is_neutral_in_color_and_keeps_mean_brightness(tmp_path):
    source = gray(tmp_path, value=120, size=(128, 128))
    out = tmp_path / 'out.png'
    G.apply(source, out, 'strong', 'small', seed=11)
    pixels = np.asarray(Image.open(out), dtype=np.int16)
    assert np.all(pixels[..., 0] == pixels[..., 1]) and np.all(pixels[..., 1] == pixels[..., 2])   # monochrome grain
    assert abs(float(pixels.mean()) - 120) < 1.5 and pixels.std() > 2


def test_strength_and_size_change_the_texture(tmp_path):
    source = gray(tmp_path, size=(128, 128))
    std = {}
    for strength in ('weak', 'strong'):
        out = tmp_path / ('%s.png' % strength)
        G.apply(source, out, strength, 'small', seed=5)
        std[strength] = np.asarray(Image.open(out), dtype=float).std()
    assert std['strong'] > std['weak'] > 0
    small, large = tmp_path / 's.png', tmp_path / 'l.png'
    G.apply(source, small, 'weak', 'small', seed=5)
    G.apply(source, large, 'weak', 'large', seed=5)
    neighbour = lambda p: np.corrcoef(*(lambda a: (a[:, :-1].ravel(), a[:, 1:].ravel()))(np.asarray(Image.open(p).convert('L'), dtype=float)))[0, 1]
    assert neighbour(large) > neighbour(small)                    # larger grain is spatially correlated


def test_highlights_and_shadows_get_less_grain(tmp_path):
    std = {}
    for value in (10, 128, 245):
        source = gray(tmp_path, 'v%d.png' % value, value=value, size=(96, 96))
        out = tmp_path / ('o%d.png' % value)
        G.apply(source, out, 'strong', 'small', seed=2)
        std[value] = np.asarray(Image.open(out), dtype=float).std()
    assert std[128] > std[10] and std[128] > std[245]


def test_exif_and_icc_are_copied_unchanged(tmp_path):
    source = tmp_path / 'shot.jpg'
    source.write_bytes(SHOT.read_bytes())
    out = tmp_path / 'shot-grain.jpg'
    G.apply(source, out, 'weak', 'small', seed=1)
    a, b = Image.open(source), Image.open(out)
    assert a.info.get('exif') == b.info.get('exif') and a.info.get('icc_profile') == b.info.get('icc_profile')


@pytest.mark.parametrize('kwargs,match', [
    (dict(strength='medium'), 'strength'),
    (dict(size='huge'), 'size'),
    (dict(seed=-1), 'seed'),
    (dict(seed=1.5), 'seed'),
    (dict(seed=True), 'seed'),
])
def test_invalid_settings_are_refused(tmp_path, kwargs, match):
    source = gray(tmp_path)
    settings = dict(strength='weak', size='small', seed=1)
    settings.update(kwargs)
    with pytest.raises(G.GrainError, match=match):
        G.apply(source, tmp_path / 'out.png', **settings)
    assert not (tmp_path / 'out.png').exists()


def test_refuses_to_overwrite_the_input_or_an_existing_file(tmp_path):
    source = gray(tmp_path)
    with pytest.raises(G.GrainError, match='input'):
        G.apply(source, source, 'weak', 'small', seed=1)
    existing = tmp_path / 'exists.png'
    existing.write_bytes(b'keep')
    with pytest.raises(G.GrainError, match='exists'):
        G.apply(source, existing, 'weak', 'small', seed=1)
    assert existing.read_bytes() == b'keep'


def test_unsupported_formats_and_modes_are_refused(tmp_path):
    rgba = tmp_path / 'rgba.png'
    Image.new('RGBA', (8, 8)).save(rgba)
    with pytest.raises(G.GrainError, match='mode'):
        G.apply(rgba, tmp_path / 'o.png', 'weak', 'small', seed=1)
    gif = tmp_path / 'x.gif'
    Image.new('L', (8, 8)).save(gif)
    with pytest.raises(G.GrainError, match='format'):
        G.apply(gif, tmp_path / 'o2.png', 'weak', 'small', seed=1)
    with pytest.raises(G.GrainError, match='output'):
        G.apply(gray(tmp_path, 'g.png'), tmp_path / 'o3.bmp', 'weak', 'small', seed=1)
