# SPDX-License-Identifier: GPL-2.0-or-later
"""Board checkpoint refusal logic on a host fake: no emulator, no firmware."""
import json

import pytest

from x100t_dev import board_checkpoint as bc

class FakeBoard:
    """Whole state is one dict; checkpoint copies it. `leak` keys survive restore, to model an incomplete keyframe."""

    def __init__(self):
        self.memory = {'ram': 0, 'ui': 3, 'menu': 0}
        self.virtual_ticks = 0
        self.leak = set()

    def checkpoint(self):
        return dict(self.memory, ticks=self.virtual_ticks)

    def restore_checkpoint(self, saved):
        for key, value in saved.items():
            if key == 'ticks':
                self.virtual_ticks = value
            elif key not in self.leak:
                self.memory[key] = value

    def inspect_memory(self, address, size):
        return bytes([self.memory['menu']])

    def state(self):
        return {}


class FakeKeys:
    def __init__(self):
        self.pressed, self.events, self._encoder_queued_until = None, [], {}


class FakeRec:
    menu_active = 0

    def __init__(self):
        self.board, self.keys = FakeBoard(), FakeKeys()


@pytest.fixture
def rec(monkeypatch):
    def modes(board):
        return dict(instructions=0, ticks=board.virtual_ticks, ui=board.memory['ui'], system=1, fsim=1)

    def hold(board, seconds):
        board.virtual_ticks += int(seconds * 1000)
        board.memory.update(board.memory.pop('pending', {}))

    def digest(board):
        return dict(state=json.dumps(board.memory, sort_keys=True), ticks=board.virtual_ticks)

    monkeypatch.setattr(bc, 'modes', modes)
    monkeypatch.setattr(bc, 'hold', hold)
    monkeypatch.setattr(bc, 'digest', digest)
    monkeypatch.setattr(bc.CardFiles, 'for_board', staticmethod(lambda board: type('Card', (), {'state': lambda self: {'busy': False}})()))
    return FakeRec()


def test_capture_and_restore_round_trip(rec):
    point = bc.capture(rec, 'quiet')
    rec.board.memory['ram'] = 7
    rec.board.virtual_ticks += 99
    bc.restore(rec, point)
    assert rec.board.memory['ram'] == 0 and not bc.validate(rec, point)


def test_capture_refuses_a_held_key(rec):
    rec.keys.pressed = {'name': 'EXE_M'}
    with pytest.raises(bc.NotReady, match='key held'):
        bc.capture(rec, 'held')


def test_capture_refuses_queued_encoder_detents(rec):
    rec.keys._encoder_queued_until = {'command_dial': 10_000_000}
    with pytest.raises(bc.NotReady, match='encoder'):
        bc.capture(rec, 'turning')


def test_capture_refuses_a_ui_still_changing(rec):
    rec.board.memory['pending'] = {'ui': 4}
    with pytest.raises(bc.NotReady, match='ui changed'):
        bc.capture(rec, 'moving')


def test_capture_refuses_unexpected_modes(rec):
    with pytest.raises(bc.NotReady, match='unexpected'):
        bc.capture(rec, 'menu', expect=lambda m: m['menu'] == 1)


def test_restore_refuses_an_incomplete_keyframe(rec):
    point = bc.capture(rec, 'quiet')
    rec.board.leak = {'ram'}
    rec.board.memory['ram'] = 5
    with pytest.raises(bc.RestoreMismatch, match='state'):
        bc.restore(rec, point)


def test_restore_resets_host_key_state(rec):
    point = bc.capture(rec, 'quiet')
    rec.keys.pressed = {'name': 'EXE_M'}
    rec.keys.events.append('press')
    rec.keys._encoder_queued_until['dial'] = 5
    bc.restore(rec, point)
    assert rec.keys.pressed is None and rec.keys.events == [] and rec.keys._encoder_queued_until == {}


def test_disposed_points_refuse(rec):
    point = bc.capture(rec, 'quiet')
    bc.dispose(point)
    with pytest.raises(RuntimeError, match='disposed'):
        bc.restore(rec, point)
