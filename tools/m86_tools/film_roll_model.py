# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 14 (X100T_M86_FILM_ROLL.md): FILM ROLL host model, extended. HOST ONLY: nothing here is built into the
mod or run in an emulator. M85's model (reports/m85_tools/film_roll_model.py, loaded by path: the m85_tools package
installs its own write guard) keeps its rules and its 27 tests; this module adds what a native roll must also survive.

Added rules (each one a test in tests/test_m86_film_roll_model.py):
  * Acquisition identity. Every exposure event carries an acquisition id (the native source is B-27's question, still
    open: X100T_M86_B27_IDENTITY.md). An id already counted is ignored, so a duplicated completion notification
    cannot use a frame; ids are kept for the current roll only.
  * Persistence. The roll is a 64-byte record (magic, version, generation, size, shot, state, recipe name, the
    previous recipe name, the last counted acquisition id, whether the previous recipe was restored, CRC-32) written as two alternating copies. The newer valid
    copy wins on boot; a torn or corrupt copy falls back to the other; neither valid means no roll is loaded (the
    camera shows NO ROLL, never a guessed count). The count is committed by writing the record after the exposure's
    file is written; power lost between the file and the record leaves that exposure uncounted (the conservative
    side: a roll may give one extra frame, never one fewer).
  * Card replacement. The record lives on the card (FUJIMOD/ROLL.BIN, beside FXSETS.BIN), as the photos do: a
    roll belongs to the card it was shot on. Inserting another card loads that card's roll, or none; the first card's
    roll is untouched and resumes when it returns.
  * Card full. A write failure counts nothing (M85). Loading a roll on a card with room for fewer frames than the
    roll's size is allowed; the remaining count shows the roll's frames, and the camera's own remaining-shots figure
    stays visible.
  * Cancel. Unloading early ends the roll INCOMPLETE. No photo is ever deleted or hidden by a roll, in any state.
  * Recipe restoration. On COMPLETE or INCOMPLETE the recipe active before loading is restored. If the camera was
    off when the record says the roll ended (power lost after the last frame's record), the next boot restores it.
  * The optional recipe lock (M85's rule) and review suppression are settings of the roll (lock, review), both on
    by default; with the lock off, recipe changes are allowed and the roll records that its recipe changed.
  * Remaining count: total - shot, never negative, never above total.
"""
import importlib.util
import struct
import zlib
from dataclasses import dataclass, field
from pathlib import Path

_M85 = Path(__file__).resolve().parents[1] / 'm85_tools' / 'film_roll_model.py'
_spec = importlib.util.spec_from_file_location('m85_film_roll_model_base', _M85)
m85 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m85)

SIZES, FRAMES, NEW_FILE_ONLY, Refused = m85.SIZES, m85.FRAMES, m85.NEW_FILE_ONLY, m85.Refused
MAGIC, VERSION, RECORD = 0x4C4F5258, 1, 64          # 'XROL'
STATES = {'LOADED': 1, 'COMPLETE': 2, 'INCOMPLETE': 3}
NAME = 16


class Roll(m85.Roll):
    """M85's roll with acquisition identity, a lock and review setting, and a changed-recipe mark."""

    def __init__(self, *args, lock=True, review=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.lock = lock
        self.review = review
        self.counted_ids = set()
        self.last_id = 0
        self.recipe_changed = False
        self.restored = False

    @classmethod
    def load(cls, total, recipe, current_recipe, lock=True, review=False):
        if total not in SIZES:
            raise Refused(f'roll size {total} is not one of {SIZES}')
        return cls(total=total, recipe=recipe, previous_recipe=current_recipe, lock=lock, review=review)

    @property
    def left(self):
        return max(0, min(self.total, self.total - self.shot))

    def change_recipe(self, what):
        if self.loaded and what in ('film', 'effect', 'recipe'):
            if self.lock:
                raise Refused('the roll is loaded: unload it to change the recipe')
            self.recipe_changed = True
        return True

    def review_shown(self):
        return not self.loaded or self.review

    def exposure(self, acquisition_id, written=True):
        """One completed acquisition, by id. Duplicates and unwritten acquisitions count nothing. Returns True when it
        counted."""
        if not self.loaded:
            raise Refused('no roll is loaded')
        if acquisition_id in self.counted_ids or not written:
            return False
        self.counted_ids.add(acquisition_id)
        self.last_id = acquisition_id
        self.shot += 1
        if self.shot == self.total:
            self._end('COMPLETE')
        return True

    def cancel(self):
        return self.unload()

    def _end(self, outcome):
        super()._end(outcome)
        self.counted_ids.clear()

    # -- persistence -------------------------------------------------------------------------------------------------
    def record(self, generation):
        name = lambda s: s.encode('ascii')[:NAME].ljust(NAME, b'\0')
        flags = (1 if self.lock else 0) | (2 if self.review else 0) | (4 if self.recipe_changed else 0) | (8 if self.restored else 0)
        body = struct.pack('<IIIHHBB2x', MAGIC, VERSION, generation, self.total, self.shot, STATES[self.outcome], flags)
        body += name(self.recipe) + name(self.previous_recipe) + struct.pack('<I', self.last_id)
        body = body.ljust(RECORD - 4, b'\0')
        return body + struct.pack('<I', zlib.crc32(body))

    @classmethod
    def parse(cls, data):
        """A record's roll and generation, or None when the record is torn, corrupt or not a roll."""
        if len(data) != RECORD or struct.unpack('<I', data[-4:])[0] != zlib.crc32(data[:-4]):
            return None
        magic, version, generation, total, shot, state, flags = struct.unpack('<IIIHHBB2x', data[:20])
        if magic != MAGIC or version != VERSION or total not in SIZES or shot > total or state not in STATES.values():
            return None
        text = lambda b: b.rstrip(b'\0').decode('ascii')
        roll = cls(total=total, recipe=text(data[20:36]), previous_recipe=text(data[36:52]), shot=shot,
                   lock=bool(flags & 1), review=bool(flags & 2))
        roll.recipe_changed = bool(flags & 4)
        roll.restored = bool(flags & 8)
        roll.last_id = struct.unpack('<I', data[52:56])[0]
        roll.outcome = next(k for k, v in STATES.items() if v == state)
        roll.loaded = roll.outcome == 'LOADED'
        return roll, generation


@dataclass
class Card:
    """A card's roll file: two record copies, written alternately; photos are a list nothing here removes."""
    copies: list = field(default_factory=lambda: [b'', b''])
    generation: int = 0
    photos: list = field(default_factory=list)

    def save(self, roll, torn=False):
        self.generation += 1
        data = roll.record(self.generation)
        if torn:
            data = data[:RECORD // 2] + bytes(RECORD // 2)
        self.copies[self.generation % 2] = data

    def boot(self):
        """The roll a cold boot finds on this card: the newer valid copy, else the other, else none."""
        found = [r for r in (Roll.parse(c) for c in self.copies if c) if r]
        if not found:
            return None
        roll, _ = max(found, key=lambda r: r[1])
        return roll


class Camera:
    """The camera's view: the inserted card, its loaded roll, the active recipe."""

    def __init__(self, card, recipe):
        self.card = card
        self.recipe = recipe
        self.roll = None

    def boot(self):
        self.roll = self.card.boot()
        if self.roll and not self.roll.loaded:
            if not self.roll.restored:                       # the roll ended while the camera was off
                self.recipe = self.roll.previous_recipe
                self.roll.restored = True
                self.card.save(self.roll)
            self.roll = None
        elif self.roll and self.roll.loaded:
            self.recipe = self.roll.recipe
        return self.roll

    def load(self, total, recipe, **settings):
        if self.roll and self.roll.loaded:
            raise Refused('a roll is already loaded')
        self.roll = Roll.load(total, recipe, self.recipe, **settings)
        self.recipe = recipe
        self.card.save(self.roll)
        return self.roll

    def shoot(self, kind, ids, written=None, power_lost_before_record=False):
        """A workflow's acquisitions by id; each written file is kept on the card whether or not the roll counts it."""
        n = len(ids)
        written = [True] * n if written is None else list(written)
        for acquisition_id, ok in zip(ids, written):
            if ok:
                self.card.photos.append((kind, acquisition_id))
            if not self.roll or not self.roll.loaded:
                continue
            counted = self.roll.exposure(acquisition_id, ok)
            if counted and power_lost_before_record:
                return self.power_cycle()
            if counted:
                self.card.save(self.roll)
                if not self.roll.loaded:
                    self.recipe = self.roll.previous_recipe
                    self.roll.restored = True
                    self.card.save(self.roll)
        return self.roll

    def unload(self):
        if self.roll and self.roll.loaded:
            self.recipe = self.roll.unload()
            self.roll.restored = True
            self.card.save(self.roll)
        return self.recipe

    def power_cycle(self):
        return self.boot()

    def replace_card(self, card):
        self.card = card
        previous = self.roll.previous_recipe if self.roll and self.roll.loaded else None
        self.roll = None
        found = self.boot()
        if not found and previous is not None:
            self.recipe = previous                           # the removed card's roll no longer sets the recipe
        return found
