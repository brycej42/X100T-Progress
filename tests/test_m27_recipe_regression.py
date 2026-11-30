# SPDX-License-Identifier: GPL-2.0-or-later
"""M27 acceptance: the recipe system is unchanged by M27's harness change (still_effects --peek, read only).

Fresh emulator boots made in M27 with the modified harness (reports/custom-run/m27-rr-*) must leave exactly the
state recorded by the corresponding M26 runs: C7 recall of the editor-singles card, a valid ISO/DR recall, and two
stock-rule refusals that roll back to the stock slot. Emulator evidence only; no camera."""
import json
from pathlib import Path

import pytest

RUNS = Path(__file__).resolve().parents[1] / 'reports/custom-run'
PAIRS = [('m27-rr-key7', 'm26-ed-key7'), ('m27-rr-iso1', 'm26-ed-iso1'), ('m27-rr-mix1', 'm26-ed-mix1'),
         ('m27-rr-iso5', 'm26-ed-iso5')]


def run(name):
    return json.loads((RUNS / name / 'run.json').read_text())


@pytest.mark.parametrize('new,old', PAIRS)
def test_recall_state_is_unchanged(new, old):
    a, b = run(new), run(old)
    assert a['failure'] is None and b['failure'] is None
    assert a['store']['readback'] == b['store']['readback']
    assert a['store']['iso']['result'] == b['store']['iso']['result']
    assert a['store']['recipe_status'] == b['store']['recipe_status']


def test_refusals_still_roll_back_to_the_stock_slot():
    from x100t_dev.custom_run import SLOTS
    for name, slot in (('m27-rr-mix1', 1), ('m27-rr-iso5', 5)):
        st = run(name)['store']
        assert st['iso']['result']['accepted'] == 0 and st['readback']['film'] == SLOTS[slot][0]
