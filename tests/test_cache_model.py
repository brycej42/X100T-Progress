# SPDX-License-Identifier: GPL-2.0-or-later
"""Maintenance orders at the seam, on a host cache model. Logic only: no hardware claim."""
import pytest

from x100t_dev import cache_model as c


def run(name, **options):
    return c.scenario(c.STRATEGIES[name], **options)


@pytest.mark.parametrize('name', ['per_line', 'whole_cache', 'uncached_alias', 'mixed_views_cleaned'])
def test_correct_orders_survive_repeated_shots(name):
    assert run(name) is None


@pytest.mark.parametrize('name', ['nothing', 'clean_only_after', 'invalidate_only_before', 'mixed_views_unsafe'])
def test_broken_orders_are_caught(name):
    assert run(name) is not None


def test_stale_clean_lines_are_what_break_a_clean_only_order():
    assert run('clean_only_after', stale=False, shots=1) is None
    assert run('clean_only_after', stale=True, shots=1)['wrong_bytes'] > 0


def test_ending_on_clean_is_saved_only_by_invalidating_first():
    assert run('whole_cache_clean_last') is None


def test_dirty_data_not_cleaned_never_reaches_the_encoder():
    machine = c.Machine()
    machine.dma_write(0x1000, bytes(64))
    machine.write(0x1000, 9)
    assert machine.dma_read(0x1000, 1) == b'\0'
    machine.clean(0x1000, 1)
    assert machine.dma_read(0x1000, 1) == b'\x09'


def test_invalidating_an_unaligned_edge_loses_a_neighbors_dirty_data():
    """RAW+JPEG's plane starts 16 bytes into a line, so a plain invalidate is unsafe at the edge."""
    machine = c.Machine()
    machine.write(0x1008, 0x5a)
    machine.invalidate(0x1010, 32)
    assert machine.read(0x1008) == 0


def test_clean_invalidate_keeps_a_neighbor_written_after_dma():
    assert run('per_line', plane=0x1010, neighbor_dirty=True, neighbor_after=True, stale=False, shots=1) is None
    assert run('whole_cache', plane=0x1010, neighbor_dirty=True, neighbor_after=True, stale=False, shots=1) is None


@pytest.mark.parametrize('name', ['per_line', 'whole_cache'])
def test_a_dirty_line_straddling_the_plane_before_dma_cannot_be_repaired(name):
    """Its write-back puts old bytes over the first bytes DMA wrote. Only ownership prevents this."""
    assert run(name, plane=0x1010, neighbor_dirty=True)['wrong_bytes'] > 0


def test_whole_cache_cost_does_not_grow_with_the_plane():
    small, large = c.Machine(), c.Machine()
    small.clean_invalidate_all()
    large.clean_invalidate_all()
    line_small, line_large = c.Machine(), c.Machine()
    line_small.clean_invalidate(0x1000, 4096)
    line_large.clean_invalidate(0x1000, 65536)
    assert small.operations == large.operations
    assert line_large.operations == 16 * line_small.operations


def test_a_plane_larger_than_the_cache_still_needs_the_final_maintenance():
    machine = c.Machine(size=1 << 12)
    size = 1 << 14
    machine.dma_write(0x1000, bytes(size))
    c.process(machine, 0x1000, size)
    assert machine.dma_read(0x1000, size) != bytes(c.effect(0) for _ in range(size))
    machine.clean_all()
    assert machine.dma_read(0x1000, size) == bytes(c.effect(0) for _ in range(size))
