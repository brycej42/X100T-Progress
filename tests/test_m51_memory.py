# SPDX-License-Identifier: GPL-2.0-or-later
"""M51 host tier: the memory layout model and its checks (src/x100t_dev/memory_layout.py), the size-optimized build,
and the recorded memory evidence in reports/m51-prov (X100T_M51_MEMORY_BUDGET.md, X100T_M51_ADDITIONAL_REGION.md).
No emulator run, no camera."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import memory_layout as ml  # noqa: E402

P = DEV / 'reports/m51-prov'
LAYOUT = json.loads((P / 'memory-layout.json').read_text())
SPILL = json.loads((P / 'spill-watch.json').read_text())
EVIDENCE = json.loads((P / 'm51.json').read_text())


# ---------------- the model ----------------
def test_regions_tile_the_candidate_without_gaps_or_overlap():
    regions = ml.REGIONS
    assert regions[0]['start'] == 0x4d0000 and regions[-1]['end'] == 0x600000
    for a, b in zip(regions, regions[1:]):
        assert a['end'] == b['start']
    assert ml.MOD_IMAGE == regions[2]['start'] and ml.STATE == regions[3]['start']


def test_state_blocks_fit_and_do_not_overlap():
    # M53 correction: x100t_fx_manage (DUPLICATE and DELETE RECIPE, +0x2a00, 0x200 bytes) is the last block now; M51's
    # 26 blocks still end at 0x29c0.
    # M57 correction: the live values moved to +0x2c00 (32 words reserved) and the DATE STAMP report follows (+0x2ca0).
    # M58 correction: x100t_fx_quality follows (+0x2ca0, 0x20). M87 correction: then the shooting options (+0x2cc0, 0x40).
    assert ml.check_state_blocks() == 0x2d00
    m51 = [b for b in ml.STATE_BLOCKS if b[0] < 0x29c0]
    assert ml.check_state_blocks(m51) == 0x29c0


def test_overlapping_state_blocks_fail():
    with pytest.raises(ml.LayoutError, match='overlap'):
        ml.check_state_blocks(((0x0, 0x100, 'a', '', ''), (0x80, 0x10, 'b', '', '')))


def test_state_past_its_region_fails():
    with pytest.raises(ml.LayoutError, match='past'):
        ml.check_state_blocks(((0xff00, 0x200, 'a', '', ''),))


def image(bytes_):
    return dict(bytes=bytes_)


def test_a_region_overrun_fails():
    with pytest.raises(ml.LayoutError, match='menu data'):
        ml.full_layout(image(1000), adapter_bytes=100, menu_end=0x5a0001)
    with pytest.raises(ml.LayoutError, match='film adapter'):
        ml.full_layout(image(1000), adapter_bytes=0x40001)
    with pytest.raises(ml.LayoutError, match='mod image'):
        ml.full_layout(image(0x50001))


def test_every_region_is_candidate_not_verified():
    layout = ml.full_layout(image(1000), 100, 0x520000)
    assert all(r['status'] == ml.CANDIDATE for r in layout['regions'])
    assert 'NO SAFE REGION VERIFIED' in layout['note']


# ---------------- the build ----------------
def test_only_management_sources_are_size_optimized():
    source = (DEV / 'src/x100t_dev/still_effects.py').read_text()
    assert "SIZE_OPTIMIZED = frozenset(('x100t_fx_recipes.c', 'x100t_fx_directory.c', 'x100t_fx_settings.c', 'x100t_fx_profiles.c'))" in source
    # M76 correction (2026-12-11, X100T_M76_MEMORY_OPTIMIZATION.md): the same four files are built with -Oz.
    # M78: the copied upstream tone-effects library (VIGNETTE) is built -Os as upstream's lib.json builds it; nothing else.
    assert "level = ['-Oz'] if source.name in SIZE_OPTIMIZED else ['-Os'] if source.name in UPSTREAM_SIZE else []" in source
    assert "UPSTREAM_SIZE = frozenset(('tone_fx.c',))" in source
    assert 'install_layout(len(code))' in source


# ---------------- recorded layout ----------------
def test_recorded_layout_fits_with_headroom():
    regions = {r['name']: r for r in LAYOUT['regions']}
    assert all(r['headroom'] is not None and r['headroom'] >= 0 for r in regions.values())
    assert regions['mod image']['used'] == LAYOUT['image']['bytes'] <= 0x50000
    assert regions['mod image']['headroom'] >= 25_000          # M50 left about 5 KB


def test_size_optimization_reclaimed_what_was_measured():
    budget = EVIDENCE['budget']
    assert budget['m50_image'] - budget['m51_image'] == budget['reclaimed'] > 20_000


@pytest.mark.parametrize('check', sorted(EVIDENCE['checks']))
def test_recorded_behavior(check):
    assert EVIDENCE['checks'][check] is True


# ---------------- the spill claim ----------------
def test_spill_watch_covered_the_unobserved_paths():
    assert SPILL['range'] == ['0x2488000', '0x2568000']
    assert {'m51-watch-menus', 'm51-watch-raw', 'm51-watch-scene'} <= set(SPILL['runs'])


def test_spill_classification_stays_unverified():
    assert SPILL['classification'].startswith('UNKNOWN')


# ---------------- inventory ----------------
def test_inventory_classes_unchanged_from_m50():
    old = json.loads((DEV / 'reports/m50-prov/feature_inventory.generated.json').read_text(encoding='utf-8'))
    new = json.loads((P / 'feature_inventory.generated.json').read_text(encoding='utf-8'))
    assert new['milestone'] == 'M51' and new['counts'] == old['counts'] and new['total'] == old['total'] == 65
    assert {r['name']: r['status'] for r in new['features']} == {r['name']: r['status'] for r in old['features']}
    assert new['counts']['HARDWARE VERIFIED'] == 0


def test_spill_rest_of_the_claim_untouched():
    assert EVIDENCE['spill_watch_rest']['records'] == 0 and EVIDENCE['spill_watch_rest']['violation'] is None
