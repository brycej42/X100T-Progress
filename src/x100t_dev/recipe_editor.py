# SPDX-License-Identifier: GPL-2.0-or-later
"""Host-only X100T recipe editor (M25).

Creates, edits, validates, saves and reloads named recipes in the card layout the X100T emulator mod reads:

    FUJIMOD/SETTINGS.JSN        {"recipes": {"c1": "FILE.JSN", ..., "c7": "FILE.JSN"}}
    FUJIMOD/RECIPES/FILE.JSN    one recipe object per file

Scope and safety:
  * Host only. It reads and writes JSON files in a directory the caller names. It never reads or writes the
    firmware image, never builds an installable or bootable artifact, and never talks to a camera.
  * Its value domains are its own tables, written from the emulator mod's parser rules. Tests compare them with
    the parser source and check every saved file against the real parser compiled for the host, so drift shows.
  * Each film and effect carries a `native` flag. Native means the stock X100T 1.11 firmware offers it; the rest
    are emulator-mod features (added films, grain, Color Chrome, halation). `native_only=True` refuses mod values
    so a recipe cannot present a mod feature as a native X100T control.
"""
from dataclasses import dataclass, field, asdict
import json
import re
from pathlib import Path

SLOTS = 7
FORMAT_VERSION = 1

# film_simulation name -> (stock film value, native on X100T 1.11)
FILMS = {
    'Provia': (0, True), 'Velvia': (3, True), 'Astia': (1, True), 'Classic Chrome': (13, True),
    'Pro Neg. Hi': (12, True), 'Pro Neg. Std': (11, True), 'Monochrome STD': (7, True), 'Monochrome': (7, True),
    'Monochrome Yellow': (9, True), 'Monochrome Red': (8, True), 'Monochrome Green': (10, True), 'Sepia': (5, True),
    'Eterna': (14, False), 'Classic Negative': (15, False), 'Eterna Bleach Bypass': (16, False),
    'Nostalgic Negative': (17, False), 'Reala Ace': (18, False),
    'Acros': (20, False), 'Acros Yellow': (21, False), 'Acros Red': (22, False), 'Acros Green': (23, False),
}
DYNAMIC_RANGES = ('DR100', 'DR200', 'DR400', 'DR-Auto')
DR_MIN_ISO = {'DR200': 400, 'DR400': 800}       # observed in the X100T emulator, see Recipe.stock_rule_warnings
WHITE_BALANCES = ('Auto', 'Daylight', 'Shade', 'Fluorescent 1', 'Fluorescent 2', 'Fluorescent 3', 'Incandescent',
                  'Underwater', 'Custom 1', 'Custom 2', 'Kelvin')
KELVINS = (2500, 2550, 2650, 2700, 2800, 2850, 2950, 3000, 3100, 3200, 3300, 3400, 3600, 3700, 3800, 4000, 4200,
           4300, 4500, 4800, 5000, 5300, 5600, 5900, 6300, 6700, 7100, 7700, 8300, 9100, 10000)
ISOS = (100, 200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 6400, 12800,
        25600, 51200)
# effect key -> allowed values (all emulator-mod effects, none native on X100T 1.11)
EFFECTS = {
    'grain_roughness': ('Off', 'Weak', 'Strong'), 'grain_size': ('Small', 'Large'),
    'halation_strength': ('Off', 'Weak', 'Medium', 'Strong', 'Ultra'), 'halation_color': ('Warm', 'Red', 'Neutral'),
    'color_chrome_effect': ('Off', 'Weak', 'Strong'), 'color_chrome_fx_blue': ('Off', 'Weak', 'Strong'),
    'halation_size': ('Realistic', 'Medium', 'Large'),     # M47; absent means Realistic, as every earlier recipe rendered
    'clarity': tuple(range(-5, 6)),                         # M47: the schema's integer; absent means 0 (skipped)
    # M55 LIGHT LEAKS, FujiMod's lower-case schema enums; absent means off, warm, off
    'light_leaks': ('off', 'subtle', 'strong'), 'light_leaks_color': ('warm', 'red', 'rainbow'), 'light_leaks_expired': ('off', 'on'),
    # M56 FILM BORDERS, FujiMod's schema enums; absent means off, negative
    'film_borders': ('off', 'on'), 'film_borders_style': ('negative', 'slide', 'instant', 'thin', 'conversion'),
    # M57 DATE STAMP, FujiMod's schema enums; absent means off, orange, year_month_day, right
    'date_stamp': ('off', 'on'), 'date_stamp_style': ('orange', 'white', 'yellow'),
    'date_stamp_format': ('year_month_day', 'day_month_year', 'month_day_year', 'time'), 'date_stamp_corner': ('right', 'left'),
    'negative': ('off', 'on'),      # M58 NEGATIVE, FujiMod's schema enum; absent means off
    'monochromatic_color': None,    # M64 MONOCHROMATIC COLOR: MONO_TEXTS, filled below; absent or "" means WC 0 MG 0
}


def mono_text(wc, mg):
    """FujiMod's monochromatic_color text for WC and MG (-9..+9), as upstream's tone_text formats it: "WC +2 MG -1",
    "" when both are 0."""
    step = lambda v: '%+d' % v if v else '0'
    return 'WC %s MG %s' % (step(wc), step(mg)) if wc or mg else ''


# The editor writes and accepts the canonical texts only (the camera's parser also reads upstream's other spellings).
MONO_TEXTS = tuple(mono_text(wc, mg) for wc in range(-9, 10) for mg in range(-9, 10))
EFFECTS['monochromatic_color'] = MONO_TEXTS
TONE_KEYS = ('highlight', 'shadow', 'color', 'sharpness', 'high_iso_nr')     # integers -2..+2
HALF_STEP_KEYS = ('highlight', 'shadow')     # M72: also -1.5, -0.5, +0.5, +1.5 (X100T_M72_TONE_RECIPE_COMPATIBILITY.md)


def is_half_step(v):
    """-1.5, -0.5, 0.5 or 1.5 exactly; integers (and 1.0) are not half steps."""
    return isinstance(v, float) and v in (-1.5, -0.5, 0.5, 1.5)
TEXT_LIMITS = {'name': 63, 'author': 127, 'description': 511}
FILE_NAME = re.compile(r'^[A-Za-z0-9_.\-]{1,47}$')
# M34: a card film is named by its card file name, as the mod's loaded_card() matches it (letter case aside). The mod's
# fx_card_id() accepts 7-12 characters: three digits (the ID, 200-215 here), up to five more, then .JSN or .JSO.
# Card films are emulator-mod films, never native.
CARD_FILM = re.compile(r'^(2(?:0\d|1[0-5]))[A-Za-z0-9_\-]{0,5}\.JS[NO]$', re.IGNORECASE)


def card_film_id(name):
    """The card film ID (200-215) a film_simulation names, or None for a built-in name."""
    m = CARD_FILM.match(name) if isinstance(name, str) else None
    return int(m.group(1)) if m else None
# Keys this body parses but does not apply (the parser marks the recipe partial).
NOT_APPLIED_ON_X100T = ('exposure_compensation_thirds',)


class RecipeError(ValueError):
    pass


@dataclass
class Recipe:
    name: str
    film_simulation: str = 'Provia'
    dynamic_range: str = 'DR100'
    white_balance: str = 'Auto'
    wb_kelvin: int | None = None
    white_balance_red: int = 0
    white_balance_blue: int = 0
    highlight: int = 0
    shadow: int = 0
    color: int = 0
    sharpness: int = 0
    high_iso_nr: int = 0
    iso: int | None = None
    exposure_compensation_thirds: int | None = None
    author: str | None = None
    description: str | None = None
    effects: dict = field(default_factory=dict)

    def validate(self, native_only=False):
        problems = []
        for key, limit in TEXT_LIMITS.items():
            text = getattr(self, key)
            if text is None:
                if key == 'name':
                    problems.append('name is required')
                continue
            if not isinstance(text, str) or not 1 <= len(text) <= limit:
                problems.append('%s must be 1..%d characters' % (key, limit))
            elif any(not (32 <= ord(c) < 127) for c in text):
                problems.append('%s must be printable ASCII' % key)
            elif '"' in text or '\\' in text:
                problems.append('%s must not contain quotes or backslashes' % key)
        film = FILMS.get(self.film_simulation)
        if film is None and card_film_id(self.film_simulation) is not None:
            film = (None, False)                       # a card film: valid here; CardLayout.save checks the card
        if film is None:
            problems.append('unknown film_simulation %r' % self.film_simulation)
        elif native_only and not film[1]:
            problems.append('%s is an emulator-mod film, not a native X100T film' % self.film_simulation)
        if self.dynamic_range not in DYNAMIC_RANGES:
            problems.append('dynamic_range must be one of %s' % (DYNAMIC_RANGES,))
        if self.white_balance not in WHITE_BALANCES:
            problems.append('white_balance must be one of %s' % (WHITE_BALANCES,))
        if self.wb_kelvin is not None and self.wb_kelvin not in KELVINS:
            problems.append('wb_kelvin must be one of the 31 stock Kelvin steps')
        if self.white_balance == 'Kelvin' and self.wb_kelvin is None:
            problems.append('white_balance Kelvin needs wb_kelvin')
        if self.white_balance != 'Kelvin' and self.wb_kelvin is not None:
            problems.append('wb_kelvin applies only with white_balance Kelvin')
        for key in ('white_balance_red', 'white_balance_blue'):
            v = getattr(self, key)
            if not isinstance(v, int) or isinstance(v, bool) or not -9 <= v <= 9:
                problems.append('%s must be an integer -9..+9' % key)
        for key in TONE_KEYS:
            v = getattr(self, key)
            if key in HALF_STEP_KEYS and is_half_step(v):       # M72: the mod's half steps (x100t_tone.c)
                if native_only:
                    problems.append('%s %s is an emulator-mod half step, not a native X100T value' % (key, v))
                continue
            if not isinstance(v, int) or isinstance(v, bool) or not -2 <= v <= 2:
                problems.append('%s must be an integer -2..+2%s' % (key, ' or a half step' if key in HALF_STEP_KEYS else ''))
        if self.iso is not None and self.iso not in ISOS:
            problems.append('iso must be one of the stock ISO menu values')
        ec = self.exposure_compensation_thirds
        if ec is not None and (not isinstance(ec, int) or isinstance(ec, bool) or not -9 <= ec <= 9):
            problems.append('exposure_compensation_thirds must be an integer -9..+9')
        for key, value in self.effects.items():
            if key not in EFFECTS:
                problems.append('unknown effect %r' % key)
            elif key == 'monochromatic_color' and value not in MONO_TEXTS:
                problems.append('monochromatic_color must be "WC n MG n" with n -9..+9 (+n, -n or 0), or "" for none')
            elif isinstance(value, bool) or value not in EFFECTS[key]:
                problems.append('%s must be one of %s' % (key, EFFECTS[key]))
            elif native_only:
                problems.append('%s is an emulator-mod effect, not a native X100T control' % key)
        if problems:
            raise RecipeError('; '.join(problems))
        return self

    def to_json(self):
        """The recipe object in the card schema, keys in a fixed order (deterministic bytes)."""
        self.validate()
        out = {'v': FORMAT_VERSION, 'name': self.name}
        for key in ('author', 'description'):
            if getattr(self, key) is not None:
                out[key] = getattr(self, key)
        out['film_simulation'] = self.film_simulation
        out['dynamic_range'] = self.dynamic_range
        out['white_balance'] = self.white_balance
        if self.wb_kelvin is not None:
            out['wb_kelvin'] = self.wb_kelvin
        out['white_balance_red'] = self.white_balance_red
        out['white_balance_blue'] = self.white_balance_blue
        for key in TONE_KEYS:
            out[key] = getattr(self, key)
        if self.iso is not None:
            out['iso'] = self.iso
        if self.exposure_compensation_thirds is not None:
            out['exposure_compensation_thirds'] = self.exposure_compensation_thirds
        for key in EFFECTS:
            if key in self.effects:
                out[key] = self.effects[key]
        return out

    def dumps(self):
        return json.dumps(self.to_json(), indent=1) + '\n'

    def capabilities(self):
        """Which parts of this recipe are native X100T settings and which are emulator-mod features."""
        film_native = FILMS[self.film_simulation][1] if self.film_simulation in FILMS else False
        return dict(film=('native' if film_native else 'emulator-mod'),
                    effects={k: 'emulator-mod' for k in self.effects},
                    not_applied_on_x100t=[k for k in NOT_APPLIED_ON_X100T if getattr(self, k) is not None])

    def stock_rule_warnings(self):
        """Valid recipes that stock's menu rules may refuse at recall (the mod then rolls back to the stock slot).
        Thresholds are the lowest ISO each DR was observed to apply at in the X100T emulator (M26 records:
        k-r5 DR200@400 and k-r6 DR400@800 applied; k-r7 DR400@500 and x-low6/x-low7 without ISO refused).
        A missing or automatic ISO depends on the live state, so it is warned about too."""
        need = DR_MIN_ISO.get(self.dynamic_range)
        if need is None:
            return []
        if self.iso is None or self.iso <= 0:
            return ['%s depends on the live ISO (needs ISO %d or higher); the recall may be refused'
                    % (self.dynamic_range, need)]
        if self.iso < need:
            return ['%s needs ISO %d or higher; ISO %d will be refused at recall' % (self.dynamic_range, need, self.iso)]
        return []

    def exif_summary(self):
        """PROTOTYPE for the FujiMod `recipe-exif` feature (M26): a deterministic one-line description of the
        recipe, suitable for an EXIF ImageDescription/UserComment. Host only; nothing writes it into a JPEG yet,
        so `recipe-exif` stays NOT_IMPLEMENTED."""
        self.validate()
        sign = lambda v: '%+d' % v
        parts = [self.film_simulation, self.dynamic_range]
        wb = '%dK' % self.wb_kelvin if self.white_balance == 'Kelvin' else self.white_balance
        parts.append('WB %s R%s B%s' % (wb, sign(self.white_balance_red), sign(self.white_balance_blue)))
        parts.append('H%s S%s C%s Sh%s NR%s' % tuple(sign(getattr(self, k)) for k in TONE_KEYS))
        if self.iso is not None:
            parts.append('ISO%d' % self.iso)
        for key in EFFECTS:
            if key in self.effects:
                parts.append('%s=%s' % (key, self.effects[key]))
        text = '%s: %s' % (self.name, ' | '.join(parts))
        return text[:255]

    @classmethod
    def from_json(cls, data):
        if not isinstance(data, dict) or data.get('v') != FORMAT_VERSION:
            raise RecipeError('not a version-%d recipe object' % FORMAT_VERSION)
        known = {'v', 'name', 'author', 'description', 'film_simulation', 'dynamic_range', 'white_balance',
                 'wb_kelvin', 'white_balance_red', 'white_balance_blue', 'iso', 'exposure_compensation_thirds',
                 *TONE_KEYS, *EFFECTS}
        unknown = sorted(set(data) - known)
        if unknown:
            raise RecipeError('keys this editor does not model: %s' % unknown)
        effects = {k: data[k] for k in EFFECTS if k in data}
        plain = {k: v for k, v in data.items() if k not in EFFECTS and k != 'v'}
        return cls(effects=effects, **plain).validate()


class CardLayout:
    """A host directory laid out like the card the emulator mod reads. Writes only inside `root`."""

    def __init__(self, root):
        self.root = Path(root)
        self.recipes = self.root / 'FUJIMOD' / 'RECIPES'
        self.settings = self.root / 'FUJIMOD' / 'SETTINGS.JSN'

    def assignments(self):
        if not self.settings.exists():
            return {}
        data = json.loads(self.settings.read_text())
        return dict(data.get('recipes', {}))

    def save(self, slot, file_name, recipe):
        """Write `recipe` to RECIPES/file_name and assign it to slot c1..c7. Other slots stay byte-identical."""
        if not 1 <= slot <= SLOTS:
            raise RecipeError('slot must be 1..%d' % SLOTS)
        if not FILE_NAME.match(file_name) or not file_name.upper().endswith('.JSN'):
            raise RecipeError('file name must be [A-Za-z0-9_.-], at most 47 characters, ending .JSN')
        body = recipe.dumps()                          # validates before anything is written
        card = card_film_id(recipe.film_simulation)
        if card is not None:
            # The mod resolves a card film only if that file loaded; a recipe naming a missing one is refused there.
            films = self.root / 'FUJIMOD' / 'FILMS'
            names = {p.name.upper() for p in films.iterdir()} if films.is_dir() else set()
            if recipe.film_simulation.upper() not in names:
                raise RecipeError('card film %s is not on this card (FUJIMOD/FILMS)' % recipe.film_simulation)
        self.recipes.mkdir(parents=True, exist_ok=True)
        (self.recipes / file_name).write_text(body)
        table = self.assignments()
        table['c%d' % slot] = file_name
        ordered = {'c%d' % n: table['c%d' % n] for n in range(1, SLOTS + 1) if 'c%d' % n in table}
        data = json.loads(self.settings.read_text()) if self.settings.exists() else {}
        data['recipes'] = ordered                      # other sections (hide-films' "films") are kept
        self.settings.write_text(json.dumps(data, indent=1) + '\n')
        return self.recipes / file_name

    def load(self, slot):
        name = self.assignments().get('c%d' % slot)
        if name is None:
            return None
        return Recipe.from_json(json.loads((self.recipes / name).read_text()))

    def card_spec(self):
        """The layout as {card path: file text}, the format the emulator harness takes with --recipe-card.
        Only the assignment file and the recipe files it names are included."""
        spec = {'FUJIMOD/SETTINGS.JSN': self.settings.read_text()}
        for name in self.assignments().values():
            spec['FUJIMOD/RECIPES/%s' % name] = (self.recipes / name).read_text()
        return spec
