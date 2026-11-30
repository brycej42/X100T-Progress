# SPDX-License-Identifier: GPL-2.0-or-later
"""Board checkpoints for X100T emulator tests. Contract: X100T_BOARD_CHECKPOINT_CONTRACT.md.

A checkpoint is the emulator's whole-board keyframe (processors, memory, scheduler, every device including
the NAND and card media) plus the little host state the key transport keeps. Capture refuses unless the
board is at an observable quiet point. Restore is checked against the digest taken at capture and refuses
on any difference. Output files written by the host are not part of a checkpoint: each run owns a folder.
"""
from copy import deepcopy
from dataclasses import dataclass, field
import hashlib
import time

from tools.emulator.prepare.card import CardFiles

from .first_start import hold, modes


class NotReady(RuntimeError):
    """The board is not at a quiet point a checkpoint may describe."""


class RestoreMismatch(RuntimeError):
    """State after restore differs from state at capture."""


def _sha(data):
    return hashlib.sha256(bytes(data)).hexdigest()


def media(board):
    """Content digests of NAND and card, and the card's contact state."""
    card = CardFiles.for_board(board)
    state = card.state()
    return dict(nand=_sha(board.nand.medium().to_bytes()),
                card=_sha(card.medium().to_bytes()) if state['present'] else None,
                card_state={key: state[key] for key in ('present', 'protected', 'busy', 'revision')})


def digest(board):
    """Whole-board fingerprint hash, clocks and media. Reads only; issues no access or tick."""
    fingerprint = board.fingerprint()
    return dict(state=fingerprint['sha256'], instructions=fingerprint['instructions'], ticks=fingerprint['virtual_ticks'], **media(board))


def host_state(keys):
    return dict(pressed=deepcopy(keys.pressed), events=deepcopy(keys.events), encoders=dict(keys._encoder_queued_until))


def readiness(rec, settle=0.5, expect=None):
    """Problems that forbid a checkpoint now; empty when the board is quiet.

    Quiet: no key held, no encoder detents queued, card not busy, no board failure, and stock's UI and system
    modes and menu flag unchanged across `settle` seconds of virtual time. `expect` is an optional predicate on
    those modes. Settling runs the board, so it is part of the preparation, not of the checkpoint.
    """
    board, keys, problems = rec.board, rec.keys, []
    if keys.pressed is not None:
        problems.append(f'key held: {keys.pressed["name"]}')
    if any(until > board.virtual_ticks for until in keys._encoder_queued_until.values()):
        problems.append('encoder detents queued')
    before = dict(modes(board), menu=board.inspect_memory(rec.menu_active, 1)[0])
    hold(board, settle)
    after = dict(modes(board), menu=board.inspect_memory(rec.menu_active, 1)[0])
    for name in ('ui', 'system', 'menu', 'fsim'):
        if before[name] != after[name]:
            problems.append(f'{name} changed while settling: {before[name]} -> {after[name]}')
    if CardFiles.for_board(board).state()['busy']:
        problems.append('card busy')
    failure = board.state().get('failure')
    if failure:
        problems.append(f'board failure: {str(failure)[:120]}')
    if expect is not None and not expect(after):
        problems.append(f'unexpected modes: {after}')
    return problems, after


@dataclass
class Point:
    label: str
    saved: object
    digest: dict
    host: dict
    modes: dict
    capture_seconds: float
    restores: list = field(default_factory=list)

    @property
    def disposed(self):
        return self.saved is None


def capture(rec, label, settle=0.5, expect=None):
    problems, observed = readiness(rec, settle, expect)
    if problems:
        raise NotReady(f'{label}: ' + '; '.join(problems))
    started = time.perf_counter()
    saved = rec.board.checkpoint()
    seconds = time.perf_counter() - started
    return Point(label, saved, digest(rec.board), host_state(rec.keys), observed, seconds)


def validate(rec, point):
    """Differences between the board now and the point; empty means identical."""
    now = digest(rec.board)
    return {key: (point.digest[key], now[key]) for key in point.digest if point.digest[key] != now[key]}


def restore(rec, point):
    """Restore the point and prove it: refuses if anything differs from the capture digest."""
    if point.disposed:
        raise RuntimeError(f'{point.label}: checkpoint was disposed')
    started = time.perf_counter()
    rec.board.restore_checkpoint(point.saved)
    restored = time.perf_counter() - started
    rec.keys.pressed = deepcopy(point.host['pressed'])
    rec.keys.events = deepcopy(point.host['events'])
    rec.keys._encoder_queued_until = dict(point.host['encoders'])
    checked = time.perf_counter()
    differences = validate(rec, point)
    check = time.perf_counter() - checked
    point.restores.append(dict(restore_seconds=restored, validate_seconds=check))
    if differences:
        raise RestoreMismatch(f'{point.label}: {differences}')
    return restored


def dispose(point):
    point.saved = None
