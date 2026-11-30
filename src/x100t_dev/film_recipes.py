# SPDX-License-Identifier: GPL-2.0-or-later
"""Run the repository's stock film-recipe extractor against X100T 1.11.

tools/film_sim_recipes.py reads X70 table addresses. This adapter resolves each
read through tables located from code (film_tables.py), so the extractor itself
stays unchanged. Addresses outside the located block refuse.
"""
from dataclasses import dataclass
import importlib.util
from pathlib import Path

from .stock_image import ROOT


def extractor():
    spec = importlib.util.spec_from_file_location('film_sim_recipes', ROOT / 'tools/film_sim_recipes.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@dataclass(frozen=True)
class Span:
    begin: int
    end: int
    delta: int


class TranslatedFirmware:
    """The extractor's Firmware interface over a StockImage and verified spans."""

    def __init__(self, image, spans):
        self.image, self.spans = image, tuple(spans)

    def translate(self, address, size):
        for span in self.spans:
            if span.begin <= address and address + size <= span.end:
                return address + span.delta
        raise KeyError(f'{address:#x} is outside every located span')

    def read(self, address, size):
        return self.image.read(self.translate(address, size), size)

    def u16(self, address):
        return int.from_bytes(self.read(address, 2), 'little')

    def u32(self, address):
        return int.from_bytes(self.read(address, 4), 'little')


# Key block: first and last X70 tables with code evidence, plus the last table's
# extent. Tone curves: 42 records located by exact byte identity at 0xb654e0.
X100T_SPANS = (Span(0x1445dec, 0x1449000, -0x11590), Span(0xb624e0, 0xb624e8 + 42 * 0x48, 0x3000))


def recipes(image, cfg_path, spans=X100T_SPANS, colorspace=0, cfg_class=None):
    module = extractor()
    firmware = TranslatedFirmware(image, spans)
    cfg = (cfg_class or module.Cfg)(cfg_path)
    films = []
    for fsim, internal, label in module.FILM_SIMS:
        films.append(dict(fsim=fsim, internal=internal, label=label,
                          **module.recipe(firmware, cfg, fsim, colorspace)))
    ids = sorted({value for film in films for tone in film['tone_curve_selectors'].values()
                  for key in ('curve_a_by_dr_slot', 'curve_b_by_dr_slot') for value in tone[key]})
    return dict(film_sims=films, curves={i: module.curve(firmware, i) for i in ids}, cfg_keys_read=len(cfg.used))
