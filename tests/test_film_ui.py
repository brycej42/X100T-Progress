# SPDX-License-Identifier: GPL-2.0-or-later
"""Film icons, text and picker order: firmware-level plans and recorded native runs."""
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image
import pytest

from x100t_dev import film_assets, film_menu, film_processing_compare as compare, hook_verify, stock_image

BASE = hook_verify.ROOT / '.tools/x100t-dev/reports'
UI = BASE / 'film-ui'
FINAL = BASE / 'film-final'
STOCK_ORDER = [0, 3, 1, 13, 12, 11]
MONOCHROME = [7, 9, 8, 10, 5]
ADDED = [14, 15, 16, 17, 18]
ACROS = [20, 21, 22, 23]
ORDER = STOCK_ORDER + ADDED + ACROS + MONOCHROME
VISIBLE = ADDED + ACROS


class ImageBoard:
    """Reads stock bytes, so a plan can be checked without an emulator."""

    def __init__(self, image):
        self.image = image

    def inspect_memory(self, address, size):
        return self.image.read(address, size)


@pytest.fixture(scope='module')
def image():
    return stock_image.load('x100t-111')


@pytest.fixture(scope='module')
def assets():
    return film_assets.load()


@pytest.fixture(scope='module')
def menu(image, assets):
    films = [(film.value, film.label) for film in assets]
    return film_menu.FilmMenu(ImageBoard(image), films, assets).plan()


def block(menu, address):
    return next(data for at, data in menu.blocks if at == address)


def new_word(menu, address):
    return next(row['new'] for row in menu.words if row['address'] == address)


def rows(menu, node):
    data = block(menu, new_word(menu, node + film_menu.NODE_RECORDS))
    return [struct.unpack('<8I', data[index:index + 32]) for index in range(0, len(data), 32)]


def children(menu, node):
    data = block(menu, new_word(menu, node + film_menu.NODE_CHILDREN))
    return list(struct.unpack(f'<{len(data) // 4}I', data))[0::2]


def test_labels_use_fujifilm_names_and_keep_jakes_source(assets):
    assert [film.label for film in assets] == ['ETERNA/CINEMA', 'CLASSIC Neg.', 'ETERNA BLEACH BYPASS', 'NOSTALGIC Neg.',
                                               'REALA ACE', 'Neutral', 'ACROS', 'ACROS+Ye FILTER', 'ACROS+R FILTER', 'ACROS+G FILTER']
    assert not any('approx' in film.label for film in assets)
    assert [film.source_label for film in assets][:5] == ['ETERNA', 'Classic Negative', 'Bleach Bypass (approx.)',
                                                          'Nostalgic Neg. (approx.)', 'REALA ACE (approx.)']


def test_descriptions_are_the_x100vi_catalog_wording(assets):
    by_slug = {film.slug: film.lines for film in assets}
    assert by_slug['eterna'] == ('Soft color and rich', 'shadow tone suitable for', 'film look movie')
    assert by_slug['classic-neg'][0] == 'Enhanced color with hard tonality'
    assert by_slug['bleach-bypass'][1] == 'and high contrast'
    assert by_slug['acros-r'] == ('Enhances contrast', 'and darkens skies', 'considerably.')
    assert by_slug['neutral'] == ()


@pytest.mark.parametrize('word', ['omit', 'approx', 'calibrat', 'x70', 'x100t', 'grain', 'unavailable'])
def test_descriptions_carry_no_implementation_notes(assets, word):
    assert not any(word in line.lower() for film in assets for line in film.lines)


def test_jakes_disclosures_stay_in_the_manifest(assets):
    rows = {row['slug']: row for row in film_assets.manifest(assets)}
    assert any('Omitted' in line or 'omitted' in line for line in rows['nostalgic-neg']['source_lines'])


def test_lines_fit_the_native_panel(assets):
    assert all(len(film.lines) <= 3 for film in assets)
    assert all(len(film.label) <= 27 for film in assets)


def test_each_film_has_distinct_vector_icons(assets):
    for icons in ([film.picker for film in assets], [film.q for film in assets]):
        assert all(blob[:4] == b'GVFF' and blob[8:12] == bytes.fromhex('02000100') for blob in icons)
        assert len(set(icons)) == 10


@pytest.mark.parametrize('dimensions,index', [(film_assets.PICKER, 0x3e0), (film_assets.Q, 0x9c2)])
def test_icon_sizes_match_x100t_stock_records(image, dimensions, index):
    width, height, kind, pointer = struct.unpack('<HHII', image.read(0x2c0910 + index * 12, 12))
    assert (width, height) == dimensions and kind == film_menu.ICON_KIND
    assert image.read(pointer, 4) == b'GVFF' and image.read(pointer + 8, 4) == bytes.fromhex('02000100')


def test_picker_order_groups_color_then_monochrome(assets):
    assert film_assets.picker_order(assets) == ORDER


@pytest.mark.parametrize('node', [*film_menu.FILM_NODES, *film_menu.BRACKET_NODES])
def test_every_picker_uses_the_order(menu, node):
    assert children(menu, node)[:-1] == ORDER
    assert 19 not in children(menu, node)


@pytest.mark.parametrize('node', [*film_menu.FILM_NODES, *film_menu.BRACKET_NODES])
def test_stock_records_stay_byte_identical(image, menu, node):
    words = struct.unpack('<11I', image.read(node, 44))
    stock_children = struct.unpack('<24I', image.read(words[8], 96))[0:22:2]
    stock = {value: struct.unpack('<8I', image.read(words[9] + index * 32, 32)) for index, value in enumerate(stock_children)}
    ordered = dict(zip(children(menu, node), rows(menu, node)))
    assert all(ordered[value] == row for value, row in stock.items())


def icon_index(value):
    return (value - 14) * 2


def test_shooting_rows_point_at_added_icons(menu):
    ordered = dict(zip(children(menu, 0xa8d094), rows(menu, 0xa8d094)))
    for value in VISIBLE:
        assert ordered[value][film_menu.ICON_FIELD] == film_menu.BITMAP_BASE + film_menu.BITMAP_LAST + 1 + icon_index(value)


def test_q_rows_point_at_the_wide_icons(menu):
    ordered = dict(zip(children(menu, 0xaa5698), rows(menu, 0xaa5698)))
    for value in VISIBLE:
        assert ordered[value][film_menu.Q_ICON_FIELD] == film_menu.BITMAP_BASE + film_menu.BITMAP_LAST + 2 + icon_index(value)


def test_neutral_keeps_its_tables_without_a_row(menu, assets):
    assert 19 in menu.hidden and not [film for film in assets if film.value == 19][0].visible
    assert any(row['label'] == 'availability sentinel' and row['new'] & 0xff == 24 for row in menu.words)


def test_description_ids_cover_each_described_film(menu):
    assert sorted(set(menu.descriptions.values()), key=str) == sorted({film.lines for film in film_assets.load() if film.lines}, key=str)


def test_stock_entries_are_guarded_before_description_branches(image):
    assert image.u32(film_menu.RESOURCE_VARIANTS) == film_menu.RESOURCE_VARIANTS_WORD
    assert image.u32(film_menu.CATALOG_TEXT) == film_menu.CATALOG_TEXT_WORD


def test_bitmap_plan_changes_every_declared_site(menu):
    labels = [row['label'] for row in menu.words]
    assert labels.count('bitmap bound') == 14 and labels.count('bitmap catalog') == 8
    assert labels.count('description branch') == 2


def test_last_stock_bitmap_record_is_kept(image, menu):
    table = next(row['new'] for row in menu.words if row['label'] == 'bitmap catalog')
    assert table  # Low half only: the table is found through the block list below.
    stock = image.read(film_menu.BITMAP_CATALOG, 12)
    assert any(data[:12] == stock and len(data) == 12 * 21 for _, data in menu.blocks)


def panel(run, index, box):
    return Image.open(FINAL / run / f'picker-{index:02d}-panel.png').convert('RGB').crop(box)


ICON = (520, 218, 586, 262)
PANEL = (210, 215, 516, 370)


def test_native_walk_selects_through_the_picker():
    report = json.loads((FINAL / 'picker/run.json').read_text())
    assert report['failure'] is None and report['after_select']['fsim'] == 14


def test_each_added_icon_renders_uniquely():
    crops = [panel('picker', index, ICON).tobytes() for index in range(6, 15)]
    assert len(set(crops)) == 9


def test_stock_rows_render_as_without_the_adapter():
    """Added rows 6-14 sit between stock rows 5 and 15."""
    for stock, added in zip(range(11), [0, 1, 2, 3, 4, 5, 15, 16, 17, 18, 19]):
        for box in (ICON, PANEL):
            assert panel('stock-picker', stock, box).tobytes() == panel('picker', added, box).tobytes()


def test_fn_path_selects_and_shoots_acros():
    report = json.loads((FINAL / 'fn/keys.json').read_text())
    assert report['rows'][-1]['fsim'] == 20 and len(report['photos']) == 1
    assert report['photos'][0]['patches'][0][0] == report['photos'][0]['patches'][0][1] == report['photos'][0]['patches'][0][2]


def test_bracket_path_stores_acros():
    assert json.loads((FINAL / 'bracket/keys.json').read_text())['rows'][-1]['brackets'] == [0, 20, 1]


def test_custom_path_reaches_acros():
    assert json.loads((FINAL / 'custom/keys.json').read_text())['rows'][-1]['fsim'] == 20


def test_english_was_set_through_a_clean_shutdown():
    report = json.loads((UI / 'lang/english3/shutdown.json').read_text())
    assert report['failure'] is None and report['halt']['kind'] == 'supply-off' and report['nand_changed_pages'] > 0


def test_classic_negative_selection_survives_a_cold_boot():
    assert json.loads((UI / 'shutdown-15/shutdown.json').read_text())['final']['fsim'] == 15
    assert json.loads((UI / 'boot-15/start.json').read_text())['after_boot']['fsim'] == 15


def test_classic_negative_keeps_jakes_calibration():
    calibrated = json.loads((hook_verify.ROOT / 'decomp/mods/lib/films/calibrated_films.json').read_text())['films'][0]
    profile = compare.profiles()[15]
    assert all(profile[key] == calibrated[key] for key in ('matrix', 'chroma', 'segments', 'points'))
    words = compare.words(json.loads((UI / 'boot-15/start.json').read_text())['words'])
    assert all(words[key] == value for key, value in compare.predicted(profile).items())


def test_stock_film_stage_matches_x70_apart_from_the_color_setting():
    rows = json.loads((UI / 'chroma-comparison.json').read_text())
    assert len(rows) == 6
    assert all(row['equal_at_scale_141'] == row['compared_words'] == 30 for row in rows)
    assert all(row['differing_at_scale_128'] == ['0x604', '0x608'] for row in rows)


def test_stock_falls_back_without_the_adapter():
    report = json.loads((UI / 'none-15/start.json').read_text())
    assert report['after_boot']['fsim'] == 0 and report['photos'][0]['patches'][0] == [59.24, 3.25, 10.46]


def test_saved_neutral_stays_active_and_recoverable():
    report = json.loads((BASE / 'acros/neutral-saved/start.json').read_text())
    assert report['failure'] is None and report['after_boot']['fsim'] == 19 and report['after_photo']['fsim'] == 19


def test_only_seven_film_picker_nodes_exist():
    assert len(json.loads((UI / 'film-nodes.json').read_text())) == 7


NATIVE = UI / 'english-native'


def test_english_walk_selects_with_native_wording():
    report = json.loads((NATIVE / 'run.json').read_text())
    assert report['failure'] is None and report['after_select']['fsim'] == 14
    labels = [row['label'] for row in report['assets'] if row['visible']]
    assert labels == [film.label for film in film_assets.load() if film.visible]


def test_english_added_panels_render_uniquely_inside_the_panel():
    crops = [Image.open(NATIVE / f'picker-{index:02d}-panel.png').convert('RGB') for index in range(6, 15)]
    assert len({crop.crop(PANEL).tobytes() for crop in crops}) == 9
    for crop in crops:
        # The panel's right edge meets the icon strip; no text pixels may cross into the gap below it.
        below = np.asarray(crop.crop((PANEL[0], PANEL[3] + 2, PANEL[2], PANEL[3] + 12)).convert('L'))
        assert below.max() < 128
