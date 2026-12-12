# SPDX-License-Identifier: GPL-2.0-or-later
"""M60: the starting card's sparse allocation budget (X100T_M60_RAW_CARD_PERSISTENCE.md).

The budget is the host's limit on retained nonzero sectors. Rebinding it must keep the card's capacity, files and
revision, and the emulator must keep refusing undersized budgets, writes past the card and writes past the budget."""
import json
import sys
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[1]
if str(DEV / 'src') not in sys.path:
    sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import still_effects  # noqa: E402
from x100t_dev.film_processing_run import CARD  # noqa: E402

native = pytest.importorskip('fujimod._native').emulator
SECTORS = 0x400000


def blank(budget):
    return native.CardMedium.blank(json.dumps(dict(sectors=SECTORS, max_dirty_sectors=budget)))


def test_the_stock_formatted_card_carries_the_factory_default_budget():
    saved = json.loads(CARD.read_bytes())
    assert saved['max_dirty'] == 65536 + 16384 == 81920
    assert saved['sectors'] == 1 << 23


def test_rebinding_keeps_capacity_files_and_revision():
    before = native.CardMedium.restored(CARD.read_bytes())
    rebound = still_effects.rebind_card_budget(CARD.read_bytes(), 327680)
    after = native.CardMedium.restored(rebound)
    assert json.loads(rebound)['max_dirty'] == 327680
    assert after.tree() == before.tree() and after.revision == before.revision
    assert after.sectors == before.sectors == 1 << 23
    assert after.sparse_sectors() == before.sparse_sectors()


def test_a_budget_below_the_retained_data_is_refused():
    retained = len(json.loads(CARD.read_bytes())['data'])
    with pytest.raises(ValueError):
        still_effects.rebind_card_budget(CARD.read_bytes(), retained - 1)


@pytest.mark.parametrize('budget', [0, (1 << 21) + 1])
def test_the_emulator_refuses_a_budget_outside_its_bound(budget):
    with pytest.raises(Exception):
        blank(budget)


def test_writes_past_the_card_stay_refused():
    card = blank(8)
    with pytest.raises(Exception):
        card.write_sectors(SECTORS, b'\1' * 512)
    with pytest.raises(Exception):
        card.write_sectors(SECTORS - 1, b'\1' * 1024)


def test_writes_past_the_budget_stay_refused_and_change_nothing():
    card = blank(2)
    card.write_sectors(100, b'\1' * 1024)
    revision = card.revision
    with pytest.raises(Exception, match='sparse allocation bound'):
        card.write_sectors(200, b'\1' * 512)
    assert card.revision == revision and sorted(card.sparse_sectors()) == [100, 101]
