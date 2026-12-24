# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 21 (X100T_M86_FILM_ROLL.md): the FILM ROLL menu proposal as a host model. HOST ONLY. It drives
film_roll_model.Camera and adds no rule about photos: nothing here can delete, hide or rename one.

Page FILM ROLL (one SHOOTING MENU row, stock's list style):
  ROLL                OFF / 12 / 24 / 36      choosing a size loads a roll; locked while one is loaded
  SELECT RECIPE       the recipe the next roll uses; locked while one is loaded
  LOCK RECIPE         ON / OFF                the roll's own setting; locked while one is loaded
  IMAGE REVIEW        OFF / ON                may change during a roll
  SHOW REMAINING      ON / OFF                a badge in live view; display only
  FINISH ROLL         only while loaded       ends it early as FINISHED
  CANCEL ROLL         only while loaded       ends it as INCOMPLETE
FINISH and CANCEL both ask for confirmation, restore the recipe in use before the roll and keep every photo; they differ
only in how the roll is reported. A finished roll never restarts by itself: ROLL reads OFF until a size is chosen."""
from m86_tools.film_roll_model import Refused, SIZES

ROWS = ('ROLL', 'SELECT RECIPE', 'LOCK RECIPE', 'IMAGE REVIEW', 'SHOW REMAINING', 'FINISH ROLL', 'CANCEL ROLL')
VALUES = {'ROLL': ('OFF', *map(str, SIZES)), 'LOCK RECIPE': ('ON', 'OFF'), 'IMAGE REVIEW': ('OFF', 'ON'), 'SHOW REMAINING': ('ON', 'OFF')}


class Menu:
    def __init__(self, camera, recipes):
        self.camera, self.recipes = camera, tuple(recipes)
        self.values = {'SELECT RECIPE': None, 'LOCK RECIPE': 'ON', 'IMAGE REVIEW': 'OFF', 'SHOW REMAINING': 'ON'}
        self.report = None

    @property
    def loaded(self):
        return bool(self.camera.roll and self.camera.roll.loaded)

    def value(self, row):
        if row == 'ROLL':
            return str(self.camera.roll.total) if self.loaded else 'OFF'
        return self.values.get(row)

    def enabled(self, row):
        if row in ('FINISH ROLL', 'CANCEL ROLL'):
            return self.loaded
        if row == 'ROLL':
            return not self.loaded and self.values['SELECT RECIPE'] in self.recipes
        return row in ('IMAGE REVIEW', 'SHOW REMAINING') or not self.loaded

    def choose(self, row, value=None, confirmed=False):
        if row not in ROWS or not self.enabled(row):
            raise Refused(f'{row} is not available')
        if row in ('FINISH ROLL', 'CANCEL ROLL'):
            if not confirmed:
                return 'CONFIRM'
            shot, total = self.camera.roll.shot, self.camera.roll.total
            self.camera.unload()
            self.report = ('FINISHED' if row == 'FINISH ROLL' else 'INCOMPLETE', shot, total)
            return self.report
        allowed = self.recipes if row == 'SELECT RECIPE' else VALUES[row]
        if value not in allowed:
            raise Refused(f'{row} has no choice {value!r}')
        if row != 'ROLL':
            self.values[row] = value
            if row == 'IMAGE REVIEW' and self.loaded:
                self.camera.roll.review = value == 'ON'
                self.camera.card.save(self.camera.roll)
        elif value != 'OFF':
            self.camera.load(int(value), self.values['SELECT RECIPE'], lock=self.values['LOCK RECIPE'] == 'ON',
                             review=self.values['IMAGE REVIEW'] == 'ON')
        return value

    def badge(self):
        """Live view's text while a roll is loaded, or None."""
        return f'{self.camera.roll.left:02d}' if self.loaded and self.values['SHOW REMAINING'] == 'ON' else None
