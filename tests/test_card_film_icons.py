# SPDX-License-Identifier: GPL-2.0-or-later
"""Card film icons: geometry of the numbered canisters, from the X100VI icon template. Static: no emulator."""
import struct

import pytest

from x100t_dev import film_assets


@pytest.fixture(scope='module')
def template():
    return next(film for film in film_assets.load() if film.slug == 'eterna')


def subpaths(blob):
    at = 0x100
    count, length = struct.unpack_from('<II', blob, at + 0x2c)
    assert length == 8 * count
    segments = blob[at + 0x34:at + 0x34 + count]
    first = (at + 0x34 + count + 3) & ~3
    paths = []
    for i, segment in enumerate(segments):
        point = struct.unpack_from('<2f', blob, first + 8 * i)
        if segment == 2:
            paths.append([])
        paths[-1].append(point)
    assert blob[first + 8 * count:] == bytes(4)
    return paths


def area(path):
    return sum(path[j][0] * path[(j + 1) % len(path)][1] - path[(j + 1) % len(path)][0] * path[j][1] for j in range(len(path))) / 2


@pytest.mark.parametrize('number', range(1, 5))
def test_slots_one_to_four_keep_their_milestone_10_numerals(template, number):
    for blob in (template.picker, template.q):
        out = film_assets.numbered_icon(blob, number)
        assert len(out) == len(blob) and len(subpaths(out)) == len(subpaths(blob))


@pytest.mark.parametrize('number', range(5, 17))
def test_segment_numbers_share_one_record_shape(template, number):
    for blob in (template.picker, template.q):
        paths = subpaths(film_assets.numbered_icon(blob, number))
        assert sum(len(p) for p in paths) == 105 and len(film_assets.numbered_icon(blob, number)) == 1260


@pytest.mark.parametrize('number', range(5, 17))
def test_segments_are_disjoint_cut_outs_inside_the_canister(template, number):
    for blob in (template.picker, template.q):
        base = subpaths(blob)
        keep = [p for p in base if len(p) != 13]
        new = [p for p in subpaths(film_assets.numbered_icon(blob, number)) if p not in keep]
        lit = [p for p in new if abs(area(p)) > 1e-6]
        table = film_assets.BLOCK_FONT if film_assets.ICON_STYLE == 'blocks' else film_assets.SEGMENTS
        assert len(lit) == sum(len(table[int(c)]) for c in str(number))
        assert all(area(p) < 0 for p in lit), 'cut-outs wind like stock perforations'
        boxes = [(min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p)) for p in lit]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], 'overlapping cut-outs fill back in'
        perforations = [p for p in keep if max(x for x, _ in p) - min(x for x, _ in p) < 5]
        for a in boxes:
            for p in perforations:
                b = (min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p))
                assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]


def test_every_number_is_a_different_icon(template):
    icons = {film_assets.numbered_icon(template.picker, n) for n in range(1, 17)}
    assert len(icons) == 16


def test_block_numerals_are_the_default_style():
    assert film_assets.ICON_STYLE == 'blocks'
    assert max(len(film_assets.BLOCK_FONT[int(a)]) + sum(len(film_assets.BLOCK_FONT[int(c)]) for c in b) for a, b in ((str(n)[0], str(n)[1:]) for n in range(5, 17))) <= film_assets.SEGMENT_RECTANGLES


@pytest.mark.parametrize('pair', ((5, 6), (8, 9), (6, 8), (3, 8)))
def test_hard_pairs_differ_by_a_whole_cell(pair):
    a, b = (set(film_assets.BLOCK_FONT[n]) for n in pair)
    assert a != b
