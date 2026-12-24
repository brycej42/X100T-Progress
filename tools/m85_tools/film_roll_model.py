# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 12 (X100T_M85_FILM_ROLL_DESIGN.md): host reference model of FILM ROLL. HOST ONLY: nothing here is
built into the mod or run in an emulator; it fixes the rules a native implementation must reproduce and its tests are
the acceptance checks for that implementation.

Correction of M84's model (X100T_M84_FILM_ROLL_DESIGN.md section 2, "Count"): M84 counted one frame per written JPEG,
so a FILM SIMULATION BKT press used three frames. A roll counts exposures, and an exposure is one completed original
acquisition from the sensor. M84's measurement (X100T_M84_CUSTOM_SETTINGS_BKT.md) is the basis: FILM SIM, ISO and WB BKT
write three JPEGs from one image-input acquisition (15 transactions at 0xfff10000); AE and DR BKT make three
acquisitions (45 transactions).

  workflow                    frames    why
  single (JPEG, RAW, RAW+JPEG)   1      one acquisition, however many files it writes
  FILM SIM / ISO / WB BKT        1      one acquisition, three developments
  AE BKT / DR BKT                3      three acquisitions
  CONTINUOUS                     n      one per acquisition that completes
  RAW CONVERSION, CROP, RESIZE   0      no acquisition: a new file from an existing one

Edge rules (each one a test):
  * An exposure counts when its acquisition completes AND at least one file from it is fully written. An acquisition
    whose every file fails (card full, write error) does not count and leaves the roll where it was.
  * A partly written series (AE BKT, card full after the first frame) counts only the acquisitions with a written
    file.
  * Power off, battery removal or a crash during an exposure: the count is committed only after the file write, so an
    interrupted exposure does not count. The record is written with its CRC; a torn record falls back to the last
    valid copy (settings format 3 keeps two).
  * Loading a roll locks the recipe: film and effect changes are refused while it is loaded (the camera asks to
    unload). Exposure, focus, drive and image size stay free.
  * The last exposure ends the roll: frames shot == frames total, the roll unloads, and the recipe that was active
    before loading is restored. A roll unloaded early is INCOMPLETE and keeps its count for the record; it is not
    resumable (a new roll starts at 0).
  * Image review is suppressed while a roll is loaded (as film gives no preview); playback is still available.
  * Sizes: 12, 24 or 36 exposures; any other value is refused.

The count source is the only native unknown: the mod has no proven per-acquisition event yet. It must not be the
still pass's per-JPEG report (that is M84's error) nor the DRIVE press counter (root 0xa9f944 +0x16BC counts presses,
M84). Locating a completed-acquisition event is blocker B-27's sibling question and is recorded with it."""
from dataclasses import dataclass, field

SIZES = (12, 24, 36)
FRAMES = {'single': 1, 'raw': 1, 'raw+jpeg': 1, 'film-bkt': 1, 'iso-bkt': 1, 'wb-bkt': 1, 'ae-bkt': 3, 'dr-bkt': 3,
          'raw-conversion': 0, 'crop': 0, 'resize': 0}
NEW_FILE_ONLY = ('raw-conversion', 'crop', 'resize')


class Refused(Exception):
    pass


@dataclass
class Roll:
    total: int
    recipe: str
    previous_recipe: str
    shot: int = 0
    loaded: bool = True
    outcome: str = 'LOADED'
    log: list = field(default_factory=list)

    @classmethod
    def load(cls, total, recipe, current_recipe):
        if total not in SIZES:
            raise Refused(f'roll size {total} is not one of {SIZES}')
        return cls(total=total, recipe=recipe, previous_recipe=current_recipe)

    @property
    def left(self):
        return self.total - self.shot

    def change_recipe(self, what):
        """Film or effect changes are refused while the roll is loaded; other settings are free."""
        if self.loaded and what in ('film', 'effect', 'recipe'):
            raise Refused('the roll is loaded: unload it to change the recipe')
        return True

    def review_shown(self):
        return not self.loaded

    def workflow(self, kind, written=None):
        """One workflow's acquisitions. `written` lists, per acquisition, whether at least one of its files was fully
        written (default: all written). Returns the active recipe after it."""
        if not self.loaded:
            raise Refused('no roll is loaded')
        if kind in NEW_FILE_ONLY:
            self.log.append((kind, 0))
            return self.recipe
        n = FRAMES.get(kind)
        if n is None:
            if kind.startswith('continuous:'):
                n = int(kind.split(':')[1])
            else:
                raise Refused(f'unknown workflow {kind}')
        written = [True] * n if written is None else list(written)
        if len(written) != n:
            raise ValueError(f'{kind} makes {n} acquisitions, not {len(written)}')
        counted = 0
        for ok in written:
            if not ok or not self.loaded:
                continue
            self.shot += 1
            counted += 1
            if self.shot == self.total:
                self._end('COMPLETE')
        self.log.append((kind, counted))
        return self.recipe if self.loaded else self.previous_recipe

    def interrupted(self):
        """Power lost during an exposure, before its file was written: nothing is committed."""
        self.log.append(('interrupted', 0))

    def unload(self):
        if self.loaded:
            self._end('INCOMPLETE' if self.shot < self.total else 'COMPLETE')
        return self.previous_recipe

    def _end(self, outcome):
        self.loaded = False
        self.outcome = outcome
