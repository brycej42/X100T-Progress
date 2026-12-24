# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track G (X100T_M82_VIGNETTE_RECIPES.md): VIGNETTE recipe workflows on the M82 default image (SMOOTH SKIN
linked), through the approved emulator and native keys. M79's card (reports/m79-prov/vignette/cards/vignette.json: A
VIGNETTE MEDIUM by FujiMod's tone_effects text; B a tone text this body cannot apply), read only.

  m82-v-recipe       A applied: VIGNETTE MEDIUM live
  m82-v-recipe-b     B applied: loads partial, VIGNETTE stays OFF
  m82-v-recipe-save  VIGNETTE WEAK, SAVE RECIPE: the new file's tone_effects is "vignette weak"
  m82-v-compare      A applied, VIGNETTE STRONG, COMPARE WITH CURRENT: only VIGNETTE differs
  m82-v-c3           A applied, saved to C3, VIGNETTE OFF, C3 selected: MEDIUM again

    python reports/m82_tools/vignette_recipes.py [--workers N]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m67_tools.recipe_runs import compare  # noqa: E402
from m79_tools.vignette_runs import media  # noqa: E402
from x100t_dev.custom_run import BACK, CREATIVE_ROW, OK, save, select, tab, text, vignette  # noqa: E402

CARD = DEV / 'reports/m79-prov/vignette/cards/vignette.json'
PROV = DEV / 'reports/m82-prov/vignette'


def peek():
    from x100t_dev import still_effects
    _, s = still_effects.build()
    PROV.mkdir(parents=True, exist_ok=True)
    f = PROV / 'peek.json'
    f.write_text(json.dumps([['0x5f1800', '0x200'], ['0x5f2c00', '0x80'], ['0x5f0c00', '0x200'],
                             [hex(s['x100t_fx_vignette']), '0x10']]) + '\n')
    return ('--peek', f)


def jobs():
    base = (*media(), '--chart', *peek(), '--recipe-card', CARD)
    return [('m82-v-recipe', (*base, '--drive', text(recipes(0)))),
            ('m82-v-recipe-b', (*base, '--drive', text(recipes(1)))),
            ('m82-v-recipe-save', (*base, '--save-media', '--drive', text(vignette(1, CREATIVE_ROW) + tab(5, 37) + [OK, OK, 'SHOW', 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2']))),
            ('m82-v-compare', (*base, '--shots', 0, '--drive', text(recipes(0) + vignette(3, CREATIVE_ROW) + compare(0)))),
            ('m82-v-c3', (*base, '--drive', text(recipes(0) + save(3) + vignette(0, CREATIVE_ROW) + select(3))))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs()):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
